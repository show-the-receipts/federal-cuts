# Federal Cuts

Tracking the federal workforce and federal awards through the DOGE era (the Department of Government Efficiency, January 20, 2025 – July 4, 2026), against a 2015–2024 baseline.

Part of [Show the Receipts](https://github.com/show-the-receipts).

**Live site:** https://show-the-receipts.github.io/federal-cuts/ (once GitHub Pages is turned on): a landing page, [the federal workforce dashboard](workforce/) and [USAID, by the Numbers](usaid/).

## Key findings (October 2024 → October 2026)

- **The federal civilian workforce fell by 292,960 people (−12.7%),** from 2,313,562 to 2,020,602. It is now smaller than it was in January 2015.
- **536,861 people left between January 2025 and October 2026,** against about 437,900 in a typical 22 months (the 2015–2024 average for the same months).
- **The peak month was September 2025:** 132,960 departures, 5.1 times a typical September. 106,886 of them were deferred resignations, which took effect at the end of that month.
- **Hiring collapsed** from 275,851 in 2024 to 125,456 in 2025. Most of the shrinkage in 2026 comes from fewer people being hired, not from more people leaving.
- **10,764 people were laid off** through reductions in force, against about 160 a year from 2015 to 2024. Another 141,139 took deferred resignations (buyouts) and 10,742 took early-retirement offers.

## Data sources

| Source | What it gives | Coverage |
|---|---|---|
| [OPM Federal Workforce Data](https://data.opm.gov) (Office of Personnel Management) | Headcount, departures by type and deferred-resignation status, new hires, by department and month | Jan 2015 – Oct 2026 |
| [DOGE Wall of Receipts](https://api.doge.gov/docs) | Grants, contracts and leases DOGE lists as terminated, with claimed savings | As of Dec 6, 2026 |
| [USAspending.gov](https://www.usaspending.gov) | Contract and grant transactions | Oct 2024 – Dec 2026 |

## Definitions

- **Departures** are OPM "separations": everyone who left a department for any reason. A departure counts as a deferred resignation whenever OPM's deferred-resignation indicator is "Y," whatever its separation type.
- **Comparisons run October to October,** because Agriculture, Interior and Treasury hire large numbers of seasonal staff each summer and tax season.
- **Not every departure traces to DOGE.** Executive orders and agency reorganization plans also drove cuts. The dashboards mark the DOGE period instead of crediting it with every change.

## Caveats

- OPM's data doesn't cover some federal employers, such as the Postal Service and intelligence agencies.
- NASA's headcount drops to about 13,900 in January 2026 and climbs back above 18,000 by October 2026, which looks like a reporting change.
- OPM's average length of service jumps between February and March 2026.
- DOGE's savings figures are its own claims. The Government Accountability Office could not verify how DOGE calculated 96% of the savings it claims for grants ([GAO-26-108615](https://www.gao.gov/products/gao-26-108615)).

## USAID deep dive

- **By country:** USAID's March 2025 list to Congress marked 5,339 of 6,237 awards as terminated (85.6%), cancelling $27.61 billion not yet committed, in 104 countries. $11.74 billion of that was in global or regional programs with no single country.
- **DOGE's hidden contracts:** the DOGE Wall of Receipts withholds the contract number, vendor and description for all 3,506 USAID contracts. Their amounts match the list to Congress, usually to the cent. 2,417 were matched (1,981 strong), covering $12.27 billion of the $13.71 billion DOGE claims.
- **Funded again:** 66 USAID awards (47 contracts and 19 grants) received $572.4 million in new funding after the date DOGE lists them as terminated.

### How countries are assigned

1. The USAID mission that managed the award.
2. For awards run from Washington or a regional mission: USAspending's place of performance, if it is an aid-recipient country.
3. Otherwise, a country named in the award's description.
4. Otherwise, "Global / not stated." Wealthy countries named as a place of performance are usually logistics hubs or headquarters (Dubai warehouses, Geneva), so they are never assigned.

### How hidden contracts are matched

DOGE's `value` for a USAID contract equals the list's Total Estimated Cost, and its `savings` equals that cost minus the obligated amount. A match on both is **strong**. A match on value alone to exactly one contract is **likely**. Round-dollar values, or contract IDs that DOGE seems to list twice, are **possible**. USAspending's award values and termination dates are the fallback.

## Repository layout

```
index.html            landing page
workforce/            federal workforce dashboard
usaid/                USAID, by the Numbers
assets/               shared styles and a small runtime (dash.js) that loads the data and draws the charts
data/raw/             source downloads, as received
data/clean/           files the dashboards read, rebuilt by scripts/run_all.sh
scripts/              cleaning and matching code (Python, plus one Node script for map outlines)
```

## Reproducing

```
pip install -r requirements.txt
npm install
bash scripts/run_all.sh
python -m http.server   # then open http://localhost:8000
```

## Publishing

In the repository's Settings → Pages, set the source to "Deploy from a branch," branch `main`, folder `/ (root)`.

## Sources for the USAID award list

The March 2025 list of active and terminated USAID awards was sent to Congress and published by Politico. The PDF is in `data/raw/usaid_list/`. 6,237 rows were extracted from it; the list's own summary counts 6,239, so 2 terminated awards are missing.

## Support this work

Show the Receipts is free and independent. If it helped you, you can leave a tip of any amount on Venmo: [venmo.com/u/isabel_almeida](https://venmo.com/u/isabel_almeida). Tips are personal gifts, not tax-deductible donations.

## License

Code: MIT (see `LICENSE`). Cleaned data: public domain, derived from U.S. government sources.
