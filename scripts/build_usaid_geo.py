"""Assign a country and region to every award on USAID's March 2025 active/terminated list.
Order: (1) the issuing mission's country; (2) for Washington bureaus and regional offices, the
USAspending place of performance (if it is an aid-recipient country, not e.g. a Geneva headquarters); (3) a country named in the award's
description (a bare "Congo" is read as DR Congo); (4) otherwise "Regional" (for regional missions) or "Global / not stated".
Also tags each award with themes from keywords in its description.
Inputs: usaid_list.csv (parsed list), USAspending contract and assistance transaction CSVs.
Usage: python scripts/build_usaid_geo.py <usaid_list.csv> <contract_tx1.csv,...> <assistance_tx1.csv,...> <out.json>
Output: usaid_awards_geo.json, {rows, meta}."""
import sys, re, json, glob, pandas as pd, pycountry

list_f, contracts_tx, assistance_tx, out = sys.argv[1:5]
L = pd.read_csv(list_f)

ALIASES = {'DROC (Congo)': 'Congo, The Democratic Republic of the', 'CONGO (KINSHASA)': 'Congo, The Democratic Republic of the',
    'CONGO (BRAZZAVILLE)': 'Congo', 'Burma': 'Myanmar', 'BURMA': 'Myanmar', 'Bosnia/Herz': 'Bosnia and Herzegovina',
    'Dijbouti': 'Djibouti', 'WB GAZA': 'Palestine, State of', 'West Bank Gaza': 'Palestine, State of', 'WEST BANK': 'Palestine, State of',
    'GAZA STRIP': 'Palestine, State of', 'Gaza': 'Palestine, State of', 'Laos': "Lao People's Democratic Republic", 'LAOS': "Lao People's Democratic Republic",
    'Vietnam': 'Viet Nam', 'VIETNAM': 'Viet Nam', 'Moldova': 'Moldova, Republic of', 'MOLDOVA': 'Moldova, Republic of', 'Syria': 'Syrian Arab Republic',
    'SYRIA': 'Syrian Arab Republic', 'Tanzania': 'Tanzania, United Republic of', 'TANZANIA': 'Tanzania, United Republic of',
    'Kosovo': 'Kosovo', 'KOSOVO': 'Kosovo', 'Guinea/Sierra Leone': 'Guinea', 'MOZAMBIQUE/OAA': 'Mozambique', 'Turkey': 'Türkiye', 'TURKEY': 'Türkiye',
    "COTE D'IVOIRE": "Côte d'Ivoire", 'IVORY COAST': "Côte d'Ivoire", 'KOREA, SOUTH': 'Korea, Republic of', 'RUSSIA': 'Russian Federation', 'IRAN': 'Iran, Islamic Republic of',
    'VENEZUELA': 'Venezuela, Bolivarian Republic of', 'BOLIVIA': 'Bolivia, Plurinational State of', 'SOUTH SUDAN': 'South Sudan', 'ESWATINI': 'Eswatini', 'SWAZILAND': 'Eswatini',
    'Timor-Leste': 'Timor-Leste', 'MACEDONIA': 'North Macedonia', 'CAPE VERDE': 'Cabo Verde', 'GAMBIA, THE': 'Gambia', 'BAHAMAS, THE': 'Bahamas'}
REGIONAL = {'RDMA/Thailand': 'Asia', 'Central Asia/Kazakhstan': 'Europe & Eurasia', 'Central Asian Republics Regio': 'Europe & Eurasia',
    'West Africa Regional': 'Africa', 'MERP (ME Regional- Frankfurt)': 'Middle East & North Africa', 'CAROU': 'Latin America & Caribbean',
    'ESC (Barbados)': 'Latin America & Caribbean'}
REGION = {}
# Only aid-recipient countries are listed: a wealthy country named in a description or as a place of
# performance is usually a logistics hub or headquarters (Dubai warehouses, Geneva), not where the aid went.
for r, names in {
    'Africa': 'Angola Benin Botswana Burkina Faso|Burundi|Cameroon|Central African Republic|Chad|Congo|Congo, The Democratic Republic of the|Côte d\'Ivoire|Djibouti|Eswatini|Ethiopia|Gambia|Ghana|Guinea|Kenya|Lesotho|Liberia|Madagascar|Malawi|Mali|Mauritania|Mozambique|Namibia|Niger|Nigeria|Rwanda|Senegal|Sierra Leone|Somalia|South Africa|South Sudan|Sudan|Tanzania, United Republic of|Togo|Uganda|Zambia|Zimbabwe|Eritrea|Cabo Verde|Gabon|Equatorial Guinea|Guinea-Bissau|Comoros|Mauritius|Seychelles|Sao Tome and Principe',
    'Asia': 'Afghanistan|Bangladesh|Bhutan|Cambodia|Fiji|India|Indonesia|Kiribati|Lao People\'s Democratic Republic|Maldives|Mongolia|Myanmar|Nepal|Pakistan|Papua New Guinea|Philippines|Solomon Islands|Sri Lanka|Thailand|Timor-Leste|Viet Nam|Vanuatu|Tonga|Samoa|Marshall Islands|Micronesia, Federated States of|Palau',
    'Middle East & North Africa': 'Algeria|Egypt|Iraq|Jordan|Lebanon|Libya|Morocco|Palestine, State of|Syrian Arab Republic|Tunisia|Yemen',
    'Europe & Eurasia': 'Albania|Armenia|Azerbaijan|Belarus|Bosnia and Herzegovina|Georgia|Kazakhstan|Kosovo|Kyrgyzstan|Moldova, Republic of|Montenegro|North Macedonia|Serbia|Tajikistan|Turkmenistan|Ukraine|Uzbekistan|Türkiye',
    'Latin America & Caribbean': 'Argentina|Barbados|Belize|Bolivia, Plurinational State of|Brazil|Colombia|Costa Rica|Cuba|Dominican Republic|Ecuador|El Salvador|Guatemala|Guyana|Haiti|Honduras|Jamaica|Mexico|Nicaragua|Panama|Paraguay|Peru|Suriname|Trinidad and Tobago|Venezuela, Bolivarian Republic of|Bahamas|Dominica|Grenada|Saint Lucia|Saint Vincent and the Grenadines|Antigua and Barbuda|Saint Kitts and Nevis'}.items():
    for n in re.split(r'\|', names.replace('Angola Benin Botswana Burkina Faso', 'Angola|Benin|Botswana|Burkina Faso')):
        REGION[n] = r

def canon(name):
    if not isinstance(name, str) or not name.strip(): return None
    n = ALIASES.get(name.strip(), name.strip())
    if n == 'Kosovo': return 'Kosovo'
    try: return pycountry.countries.lookup(n).name
    except LookupError:
        try: return pycountry.countries.search_fuzzy(n.title())[0].name
        except LookupError: return None

def iso_n(name):
    if name == 'Kosovo': return '-99'
    if name == 'Palestine, State of': return '275'
    try: return pycountry.countries.lookup(name).numeric
    except LookupError: return None

DISPLAY = {'Congo, The Democratic Republic of the': 'DR Congo', 'Tanzania, United Republic of': 'Tanzania', 'Palestine, State of': 'West Bank & Gaza',
    'Moldova, Republic of': 'Moldova', "Lao People's Democratic Republic": 'Laos', 'Viet Nam': 'Vietnam', 'Syrian Arab Republic': 'Syria',
    'Bolivia, Plurinational State of': 'Bolivia', 'Venezuela, Bolivarian Republic of': 'Venezuela', 'Iran, Islamic Republic of': 'Iran',
    'Korea, Republic of': 'South Korea', 'Russian Federation': 'Russia', 'Micronesia, Federated States of': 'Micronesia'}

# place of performance from USAspending
pop = {}
for f in contracts_tx.split(','):
    c = pd.read_csv(f, low_memory=False, usecols=['award_id_piid', 'primary_place_of_performance_country_name'])
    pop.update(dict(zip(c.award_id_piid, c.primary_place_of_performance_country_name)))
for f in assistance_tx.split(','):
    a = pd.read_csv(f, low_memory=False, usecols=['award_id_fain', 'primary_place_of_performance_country_name'])
    pop.update(dict(zip(a.award_id_fain, a.primary_place_of_performance_country_name)))

names_for_search = sorted({DISPLAY.get(k, k) for k in REGION} | set(REGION) | {'Gaza', 'West Bank', 'Burma', 'Congo', 'DRC', 'Tanzania', 'Vietnam', 'Syria', 'Laos', 'Moldova', 'Democratic Republic of the Congo', 'Republic of Congo', 'Congo-Brazzaville'}, key=len, reverse=True)
search_alias = {'Democratic Republic of the Congo': 'Congo, The Democratic Republic of the', 'Congo': 'Congo, The Democratic Republic of the',
                'Republic of Congo': 'Congo', 'Congo-Brazzaville': 'Congo', 'Gaza': 'Palestine, State of', 'West Bank': 'Palestine, State of', 'DRC': 'Congo, The Democratic Republic of the',
                'Burma': 'Myanmar', 'Tanzania': 'Tanzania, United Republic of', 'Vietnam': 'Viet Nam', 'Syria': 'Syrian Arab Republic',
                'Laos': "Lao People's Democratic Republic", 'Moldova': 'Moldova, Republic of', 'DR Congo': 'Congo, The Democratic Republic of the'}
inv_display = {v: k for k, v in DISPLAY.items()}

def from_text(t):
    if not isinstance(t, str): return None
    for n in names_for_search:
        if re.search(r'\b' + re.escape(n) + r'\b', t, flags=re.I if len(n) > 4 else 0):
            n2 = search_alias.get(n, inv_display.get(n, n))
            return n2 if n2 in REGION else canon(n2)
    return None

THEMES = [('HIV/AIDS', r'HIV|AIDS\b|PEPFAR'), ('Tuberculosis', r'TUBERCULOSIS|\bTB\b'), ('Malaria', r'MALARIA'),
    ('Polio & immunization', r'POLIO|IMMUNI|VACCIN'), ('Maternal, child & reproductive health', r'MATERNAL|CHILD HEALTH|NEWBORN|FAMILY PLANNING|REPRODUCTIVE|FP/RH|RMNCH|MNCH'),
    ('Food, nutrition & farming', r'FOOD|NUTRITION|HUNGER|AGRICULT'), ('Humanitarian & emergency aid', r'HUMANITARIAN|EMERGENCY|REFUGEE|DISPLACED|RELIEF|LIFESAVING|SHELTER'),
    ('Water & sanitation', r'WATER|SANITATION|\bWASH\b'), ('Education', r'EDUCATION|LITERACY|SCHOOL|SCHOLARSHIP'),
    ('Democracy, rights & governance', r'DEMOCRA|GOVERNANCE|ELECTION|CIVIL SOCIETY|RULE OF LAW|HUMAN RIGHTS|MEDIA|ANTI-CORRUPTION'),
    ('Economic growth & trade', r'ECONOMIC|TRADE|MARKET|ENTERPRISE|PRIVATE SECTOR|INVESTMENT'), ('Climate, environment & energy', r'CLIMATE|ENVIRONMENT|ENERGY|BIODIVERS|FOREST|CONSERVATION')]

rows = []
for _, r in L.iterrows():
    office = r.office if isinstance(r.office, str) else ''
    mission = office.split('/', 1)[1] if office.startswith('USAID/') else ('Kenya' if office == 'American Embassy Nairobi' else None)
    country = region = None; method = None
    if mission and mission in REGIONAL:
        region = REGIONAL[mission]
    elif mission:
        country = canon(mission); method = 'mission' if country else None
    if not country:
        p = pop.get(r.award_id) or pop.get(r.piid)
        if isinstance(p, str) and p.upper() != 'UNITED STATES':
            country = canon(p)
            if country not in REGION: country = None  # e.g. Geneva or Rome headquarters of a UN agency, not where the aid went
            method = 'USAspending place of performance' if country else None
    if not country:
        country = from_text(r.description); method = 'named in description' if country else None
    if country:
        region = REGION.get(country, region or 'Other')
        label = DISPLAY.get(country, country)
    else:
        label = ('Regional: ' + region) if region else 'Global / not stated'
        region = region or 'Global / not stated'; method = 'regional mission' if region != 'Global / not stated' else 'none'
    desc = re.sub(r'\s+', ' ', str(r.description or '')).strip()
    themes = [t for t, p in THEMES if re.search(p, desc.upper())]
    tec = float(r.total_estimated_cost or 0); obl = float(r.obligated or 0)
    rows.append({'award_id': r.award_id, 'status': r.status, 'recipient': r.vendor if isinstance(r.vendor, str) else '',
        'description': desc[:220], 'office': office, 'country': label, 'iso_n': iso_n(country) if country else None,
        'region': region, 'country_method': method, 'total_estimated_cost': round(tec, 2), 'obligated': round(obl, 2),
        'unobligated': round(tec - obl, 2), 'themes': '; '.join(themes), 'start': r.start, 'end': r.end})

df = pd.DataFrame(rows)
print(df.country_method.value_counts().to_dict())
t = df[df.status == 'terminated']
print('terminated by region ($B unobligated)', (t.groupby('region').unobligated.sum() / 1e9).round(2).to_dict())
print((t.groupby('country').agg(n=('award_id', 'size'), cut=('unobligated', 'sum')).sort_values('cut', ascending=False).head(15)))
meta = [{'label': 'build_usaid_geo.py', 'value': open(__file__).read(), 'type': 'code', 'lang': 'python'},
        {'label': 'Inputs', 'value': 'USAID active/terminated award list sent to Congress, March 2025 (PDF via Politico, parsed: 6,237 rows); USAspending USAID contract and assistance transactions, Oct 2024 - Dec 2026 (place of performance)'}]
json.dump({'rows': json.loads(df.to_json(orient='records')), 'meta': meta}, open(out, 'w'))
