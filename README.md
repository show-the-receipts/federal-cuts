# Federal Cuts

Tracking the federal workforce and federal awards through the DOGE era (the Department of Government Efficiency, January 20, 2025 – July 4, 2026), against a 2015–2024 baseline.

Part of [Show the Receipts](https://github.com/show-the-receipts).

## Key findings (October 2024 → October 2026)

- **The federal civilian workforce fell by 292,960 people (−12.7%),** from 2,313,562 to 2,020,602. It is now smaller than it was in January 2015.
- **536,861 people left between January 2025 and October 2026,** against about 437,900 in a typical 22 months (the 2015–2024 average for the same months).
- **The peak month was September 2025:** 132,960 departures, 5.1 times a typical September. 106,886 of them were deferred resignations, which took effect at the end of that month.
- **Hiring collapsed** from 275,851 in 2024 to 125,456 in 2025. Most of the shrinkage in 2026 comes from fewer people being hired, not from more people leaving.
- **10,765 people were laid off** through reductions in force. From 2015 to 2024, layoffs averaged about 400 a year.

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

## Repository layout (planned)

```
data/raw/        source downloads, as received
data/clean/      tidy CSVs used by the dashboards
scripts/         cleaning and matching code (Python)
site/            the dashboard pages
```

## Reproducing

1. Download the raw files listed above into `data/raw/`.
2. Run the cleaning scripts in `scripts/` to rebuild `data/clean/`.
3. Open the site locally.

## License

Code: MIT. Cleaned data: public domain, derived from U.S. government sources.
