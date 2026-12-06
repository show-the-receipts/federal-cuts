"""Match DOGE's redacted USAID contracts to contract IDs, and find new money after termination.
Inputs: DOGE contracts CSV (api.doge.gov), the March 2025 USAID active/terminated list sent to
Congress (parsed from PDF to CSV), and USAspending USAID contract transactions (Oct 2024 - Dec 2026).
Usage: python scripts/build_usaid_matched.py <doge_contracts.csv> <usaid_list.csv> <contract_tx1.csv,tx2.csv,...>
       <out_matched.json> <out_after.json> <doge_grants.csv> <assistance_tx1.csv,tx2.csv,...>
Outputs: usaid_matched.json (one row per DOGE USAID contract) and usaid_after.json (matched
contracts and grants that received new obligations after DOGE's termination date)."""
import sys, json, pandas as pd
doge_f, list_f, tx_f, out1, out2, grants_f, gtx_f = sys.argv[1:8]
r2 = lambda s: pd.to_numeric(s, errors='coerce').round(2)
L = pd.read_csv(list_f); L['v'] = r2(L.total_estimated_cost); L['u'] = r2(L.total_estimated_cost - L.obligated)
c = pd.read_csv(doge_f); c = c[c.agency == 'USAID'].reset_index(drop=True)
c['v'] = r2(c.value); c['s'] = r2(c.savings); c['ddate'] = pd.to_datetime(c.deleted_date, errors='coerce')
tx = pd.concat([pd.read_csv(f, low_memory=False) for f in tx_f.split(',')]).drop_duplicates('contract_transaction_unique_key')
tx['action_date'] = pd.to_datetime(tx.action_date)
g = tx.sort_values('action_date').groupby('award_id_piid')
aw = pd.DataFrame({'recipient': g.recipient_name.last(), 'program': g.prime_award_base_transaction_description.last(),
    'potential': r2(g.potential_total_value_of_award.last()), 'current': r2(g.current_total_value_of_award.last()),
    'term_date': tx[tx.action_type.str.startswith('TERMINATE', na=False)].groupby('award_id_piid').action_date.min()}).reset_index()
Lt = L[L.status == 'terminated']
by_vu = Lt.groupby(['v', 'u']).piid.apply(list).to_dict(); by_v = Lt.groupby('v').piid.apply(list).to_dict()
by_p = aw.groupby('potential').award_id_piid.apply(list).to_dict(); by_c = aw.groupby('current').award_id_piid.apply(list).to_dict()
piids, hows = [], []
for _, r in c.iterrows():
    piid = how = None
    a = by_vu.get((r.v, r.s), [])
    if len(set(a)) == 1: piid, how = a[0], 'list: value + savings'
    else:
        a = by_v.get(r.v, [])
        if len(set(a)) == 1: piid, how = a[0], 'list: value'
    if not piid:
        b = list(set(by_p.get(r.v, []) + by_c.get(r.v, [])))
        if len(b) == 1: piid, how = b[0], 'USAspending: value'
        elif len(b) > 1 and pd.notna(r.ddate):
            tb = aw[aw.award_id_piid.isin(b)]; tb = tb[(tb.term_date - r.ddate).abs() <= pd.Timedelta(days=21)]
            if len(tb) == 1: piid, how = tb.award_id_piid.iloc[0], 'USAspending: value + date'
    piids.append(piid); hows.append(how)
c['piid'] = piids; c['match'] = hows
Lu = L.drop_duplicates('piid')[['piid', 'vendor', 'description', 'office', 'status']].rename(columns={'vendor': 'list_vendor', 'description': 'list_description', 'status': 'list_status'})
m = c.drop(columns=['vendor', 'description']).merge(Lu, on='piid', how='left').merge(aw.rename(columns={'award_id_piid': 'piid'}), on='piid', how='left')
m['vendor'] = m.list_vendor.fillna(m.recipient)
m['individual_psc'] = m.vendor.eq('DOMESTIC AWARDEES (UNDISCLOSED)')
m['date_gap'] = (m.term_date - m.ddate).dt.days
m['dup'] = m.piid.notna() & m.piid.duplicated(keep=False)
def conf(r):
    if not isinstance(r.match, str): return 'unmatched'
    if r.dup: return 'possible'
    if r.match in ('list: value + savings', 'USAspending: value + date') or (pd.notna(r.date_gap) and abs(r.date_gap) <= 21): return 'strong'
    if r.v % 1000 == 0: return 'possible'
    return 'likely'
m['confidence'] = m.apply(conf, axis=1)
m['program'] = m.list_description.fillna(m.program).fillna('').str.replace(r'\s+', ' ', regex=True).str.slice(0, 200)
# new money after DOGE's termination date (USAspending termination date if recorded, else DOGE's date)
u = m.dropna(subset=['piid']).drop_duplicates('piid')
t = tx.merge(u[['piid', 'term_date', 'ddate', 'vendor', 'program', 's', 'confidence', 'list_status']], left_on='award_id_piid', right_on='piid')
t = t[(t.action_date > t.term_date.fillna(t.ddate)) & (t.federal_action_obligation > 0)]
after = t.groupby('piid').agg(vendor=('vendor', 'first'), program=('program', 'first'), doge_claimed_savings=('s', 'first'),
    confidence=('confidence', 'first'), congress_list_status=('list_status', 'first'), doge_end_date=('ddate', 'first'),
    termination_recorded=('term_date', lambda x: bool(x.notna().any())), new_money=('federal_action_obligation', 'sum'),
    funding_actions=('action_date', 'size'), last_funded=('action_date', 'max')).reset_index().sort_values('new_money', ascending=False)
after['type'] = 'Contract'
# grants: DOGE grant links carry the award ID (FAIN); otherwise match amounts to the Congress list
gr = pd.read_csv(grants_f); gr = gr[gr.agency == 'USAID'].copy()
gr['piid'] = gr.link.str.extract(r'ASST_NON_([^_]+)_')[0]
gr['ddate'] = pd.to_datetime(gr.date, errors='coerce'); gr['s'] = r2(gr.savings); gr['v'] = r2(gr.value)
key = L[L.status == 'terminated'].groupby(['v', 'u']).award_id.apply(lambda x: list(set(x))).to_dict()
nl = gr.piid.isna()
gr.loc[nl, 'piid'] = [(lambda a: a[0] if len(a) == 1 else None)(key.get((r.v, r.s), [])) for _, r in gr[nl].iterrows()]
gr['list_status'] = gr.piid.map(L.drop_duplicates('award_id').set_index('award_id').status)
gtx = pd.concat([pd.read_csv(f, low_memory=False) for f in gtx_f.split(',')]); gtx = gtx[gtx.award_id_fain.notna()]
gtx['action_date'] = pd.to_datetime(gtx.action_date)
gterm = set(gtx[gtx.transaction_description.str.contains('TERMINAT', na=False) | gtx.action_type_description.str.contains('TERMINAT', case=False, na=False)].award_id_fain)
gu = gr.dropna(subset=['piid']).drop_duplicates('piid')
gt = gtx.merge(gu[['piid', 'ddate', 'recipient', 'description', 's', 'list_status']], left_on='award_id_fain', right_on='piid')
gt = gt[(gt.action_date > gt.ddate) & (gt.federal_action_obligation > 0)]
gafter = gt.groupby('piid').agg(vendor=('recipient', 'first'), program=('description', 'first'), doge_claimed_savings=('s', 'first'),
    congress_list_status=('list_status', 'first'), doge_end_date=('ddate', 'first'), new_money=('federal_action_obligation', 'sum'),
    funding_actions=('action_date', 'size'), last_funded=('action_date', 'max')).reset_index()
gafter['termination_recorded'] = gafter.piid.isin(gterm); gafter['confidence'] = 'strong'; gafter['type'] = 'Grant'
gafter['program'] = gafter.program.fillna('').str.replace(r'\s+', ' ', regex=True).str.slice(0, 200)
after = pd.concat([after, gafter], ignore_index=True).sort_values('new_money', ascending=False)
after['new_money'] = after.new_money.round(2)
for col in ['doge_end_date', 'last_funded']: after[col] = after[col].dt.strftime('%Y-%m-%d')
cols = ['deleted_date', 'v', 's', 'piid', 'confidence', 'match', 'vendor', 'individual_psc', 'office', 'program', 'list_status']
rows = m[cols].rename(columns={'deleted_date': 'doge_end_date', 'v': 'doge_value', 's': 'doge_claimed_savings', 'piid': 'contract_id', 'match': 'match_method', 'office': 'usaid_office', 'list_status': 'congress_list_status'})
code = open(__file__).read()
meta = [{'label': 'build_usaid_matched.py', 'value': code, 'type': 'code', 'lang': 'python'},
        {'label': 'Inputs', 'value': 'doge_contracts_2026-12-06.csv; doge_grants_2026-12-06.csv; USAspending USAID assistance (grant) transactions Oct 1, 2024 - Sep 30, 2026; USAID active/terminated award list sent to Congress, March 2025 (PDF via Politico, parsed with pdfplumber: 6,237 rows); USAspending USAID contract transactions Oct 1, 2024 - Dec 2, 2026 (3 downloads, Dec 6, 2026)'}]
clean = lambda df: json.loads(df.to_json(orient='records'))
json.dump({'rows': clean(rows), 'meta': meta}, open(out1, 'w'))
json.dump({'rows': clean(after), 'meta': meta}, open(out2, 'w'))
print(rows.confidence.value_counts().to_dict(), after.groupby('type').new_money.agg(['size','sum']).to_dict())
