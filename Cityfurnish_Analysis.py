"""Reproduce Cityfurnish analysis with pandas.
Run: python Cityfurnish_Analysis.py --data-dir . --output-dir outputs
"""
from pathlib import Path
import argparse
import pandas as pd

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--data-dir',default='.')
    ap.add_argument('--output-dir',default='outputs')
    a=ap.parse_args(); d=Path(a.data_dir); o=Path(a.output_dir); o.mkdir(parents=True,exist_ok=True)
    c=pd.read_csv(d/'customers.txt',parse_dates=['signup_date'])
    r=pd.read_csv(d/'rentals.txt',parse_dates=['start_date','end_date'])
    p=pd.read_csv(d/'payments.txt',parse_dates=['payment_date'])

    # A1: rental starts by start month; successful collections by payment month.
    starts=r.groupby(r.start_date.dt.to_period('M')).size().rename('new_rentals')
    good=p[p.status.str.lower().eq('success')].copy()
    cash=good.groupby(good.payment_date.dt.to_period('M')).amount.sum().rename('successful_collections')
    a1=pd.concat([starts,cash],axis=1).fillna(0).reset_index()
    a1.columns=['month','new_rentals','successful_collections']; a1.month=a1.month.astype(str)

    # A2: all recorded rentals closed by signup + 3 calendar months; zero-rental customers do not qualify.
    cr=c[['customer_id','signup_date']].merge(r[['rental_id','customer_id','end_date','status']],on='customer_id',how='left')
    cr['qualified_rental']=cr.rental_id.notna() & cr.status.str.lower().eq('closed') & cr.end_date.notna() & (cr.end_date<=cr.signup_date+pd.DateOffset(months=3))
    co=cr.groupby(['customer_id','signup_date'],as_index=False).agg(rental_count=('rental_id','count'),timely_closed=('qualified_rental','sum'))
    co['cohort_month']=co.signup_date.dt.to_period('M').astype(str)
    co['qualified']=(co.rental_count>0)&(co.rental_count==co.timely_closed)
    a2=co.groupby('cohort_month').agg(cohort_customers=('customer_id','count'),successful_customers=('qualified','sum')).reset_index()
    a2['cohort_rate_pct']=(100*a2.successful_customers/a2.cohort_customers).round(2)

    # A3: attempt-level payment success; duration only for closed rentals.
    pc=p.merge(r[['rental_id','customer_id']],on='rental_id').merge(c[['customer_id','channel']],on='customer_id')
    a3p=pc.groupby('channel').agg(payment_attempts=('payment_id','count'),successful_attempts=('status',lambda s:s.str.lower().eq('success').sum())).reset_index()
    a3p['success_rate_pct']=(100*a3p.successful_attempts/a3p.payment_attempts).round(2)
    closed=r[r.status.str.lower().eq('closed')&r.end_date.notna()].copy()
    closed['duration_days']=(closed.end_date-closed.start_date).dt.days
    a3d=closed.merge(c[['customer_id','channel']],on='customer_id').groupby('channel').agg(closed_rentals=('rental_id','count'),avg_duration_days=('duration_days','mean')).reset_index()
    a3d.avg_duration_days=a3d.avg_duration_days.round(2)

    # B: quality checks.
    dup=p[p.duplicated('payment_id',keep=False)]
    joined=p.merge(r[['rental_id','monthly_rent']],on='rental_id',how='left',indicator=True)
    mismatch=joined[(joined._merge=='both')&(joined.amount!=joined.monthly_rent)]
    invalid=p[~p.rental_id.isin(r.rental_id)]
    no_success=r[~r.rental_id.isin(good.rental_id)]

    # C: post-end-date payments; distinguish all statuses from successful collections.
    t=p.merge(r[['rental_id','end_date']],on='rental_id',how='left')
    late=t[t.end_date.notna()&(t.payment_date>t.end_date)].copy()
    late['days_after_end_date']=(late.payment_date-late.end_date).dt.days
    late_success=late[late.status.str.lower().eq('success')]
    total_success=good.amount.sum()
    checks={
      'customers':len(c),'rentals':len(r),'payments':len(p),
      'duplicate_payment_id_rows':len(dup),'amount_mismatch_rows':len(mismatch),'invalid_rental_refs':len(invalid),
      'rentals_without_successful_payment':len(no_success),'successful_attempts':len(good),
      'failed_attempts':int(p.status.str.lower().eq('failed').sum()),'successful_payment_value':int(total_success),
      'after_end_all_rows':len(late),'after_end_success_rows':len(late_success),
      'after_end_failed_rows':int(late.status.str.lower().eq('failed').sum()),
      'after_end_success_value':int(late_success.amount.sum()),
      'unique_rentals_after_end_all_statuses':int(late.rental_id.nunique()),
      'unique_rentals_after_end_success_only':int(late_success.rental_id.nunique()),
      'after_end_success_share_pct':round(100*late_success.amount.sum()/total_success,2),
      'after_end_success_median_delay_days':int(late_success.days_after_end_date.median()),
      'after_end_success_mean_delay_days':round(late_success.days_after_end_date.mean(),2),
      'after_end_success_max_delay_days':int(late_success.days_after_end_date.max())}
    with pd.ExcelWriter(o/'Cityfurnish_analysis_results.xlsx') as w:
      a1.to_excel(w,sheet_name='Monthly_Pandas',index=False); a2.to_excel(w,sheet_name='Cohorts',index=False)
      a3p.to_excel(w,sheet_name='Channel_Payments',index=False); a3d.to_excel(w,sheet_name='Channel_Duration',index=False)
      dup.to_excel(w,sheet_name='Duplicate_IDs',index=False); mismatch.to_excel(w,sheet_name='Amount_Mismatches',index=False)
      invalid.to_excel(w,sheet_name='Invalid_Rental_Refs',index=False); late.to_excel(w,sheet_name='After_End_Date',index=False)
    pd.Series(checks,name='value').to_csv(o/'verification_summary.csv')
    print('\nA1\n',a1.to_string(index=False),'\nA2\n',a2.to_string(index=False),'\nA3 payments\n',a3p.to_string(index=False),'\nA3 duration\n',a3d.to_string(index=False),'\nChecks\n',checks)
if __name__=='__main__': main()
