"""Clean OPM Federal Workforce Data Table Builder exports into tidy CSVs.
Usage: python scripts/clean_opm.py data/raw/opm data/clean
Drops each export's header notes and its Total row; reshapes headcount to one row per department and month."""
import sys, pandas as pd
raw, out = sys.argv[1:3]
d = pd.read_csv(f'{raw}/separations_dept_month_type_drp.csv', skiprows=8)
d = d[d.Department != 'Total']
d.columns = ['department', 'month', 'separation_type', 'drp', 'employees']
d = d.astype({'month': int, 'employees': int})
d.to_csv(f'{out}/opm_departures_2015_2026.csv', index=False)
h = pd.read_csv(f'{raw}/employment_month_dept.csv', skiprows=8).rename(columns={'Snapshot date': 'month'}).drop(columns=['Total'])
h = h.melt(id_vars='month', var_name='department', value_name='employees').dropna()
h = h.astype({'month': int, 'employees': int}).sort_values(['month', 'department'])
h.to_csv(f'{out}/opm_headcount_2015_2026.csv', index=False)
a = pd.read_csv(f'{raw}/accessions_dept_month.csv', skiprows=8)
a = a[a.Department != 'Total']
a.columns = ['department', 'month', 'employees']
a = a.astype({'month': int, 'employees': int})
a.to_csv(f'{out}/opm_hires_2015_2026.csv', index=False)
print('departures', len(d), d.employees.sum(), '| headcount', len(h), '| hires', len(a), a.employees.sum())
