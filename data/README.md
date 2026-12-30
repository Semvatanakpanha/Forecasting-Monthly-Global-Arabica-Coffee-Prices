# Data record | Other Mild Arabica

**Source:** International Monetary Fund, Primary Commodity Prices, *Global price of Coffee, Other Mild Arabica* [PCOFFOTMUSDM], retrieved from FRED, Federal Reserve Bank of St. Louis. [Series and notes](https://fred.stlouisfed.org/series/PCOFFOTMUSDM) · [CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PCOFFOTMUSDM).

## Two observation cutoffs

| Use | File in `raw/` | Months, inclusive | Rows | Retrieval date |
|---|---|---|---:|---|
| Original development and evaluation | `global_arabica_coffee_prices.csv` | Jan 1992–Oct 2026 | 418 | 15 Dec 2026, per group records |
| Updated operational forecast only | `fred_through_2026_11.csv` | Jan 1992–Nov 2026 | 419 | 30 Dec 2026 |

The November observation was published in the 17 December FRED update. All earlier month/value pairs agree with the original file. These files overlap; never concatenate them. The final notebook checks agreement before using the additional month. The frozen October snapshot remains the basis of every reported evaluation.

## Schema and checks

- `observation_date`: `YYYY-MM-DD`, first day of the reference month. It labels the month of the average, **not** the publication date.
- `PCOFFOTMUSDM`: monthly global benchmark, nominal US cents per pound, not seasonally adjusted. Divide by 100 to get USD/lb. The price paid to a supplier may include a quality differential, shipping, taxes and currency conversion.
- Both files must contain the stated continuous monthly calendar in order, one value per month, with finite, positive prices. An unexpected date, duplicated row, gap or invalid price stops processing. Check any discrepancy against the source before changing it. No prices are interpolated, capped or deleted. Large movements are economically plausible; price data alone cannot establish their causes.
- Training covers 25 full annual cycles. Five more years support comparison; Jan 2022–Oct 2026 remains separate until the model rules have been chosen. This provides 58 one-step test targets; longer horizons have fewer eligible targets.

## Reproducing the input

Use the included files for exact replication. For independent retrieval, open the CSV link, retain both columns, select monthly rows from January 1992 through the chosen cutoff, and compare with the corresponding file. Use the recorded names above. Later releases may revise history; preserve any revised download separately and report differences. SHA-256 fingerprints of the original bytes:

```text
ae230fc06a2038506ee4c9422170102fb885e2b544df11a56cc10800753c607c  global_arabica_coffee_prices.csv
d17f63a0fe4713336208feb9017c19e36fb8a1a93e7d55ac0e0baba7364e6e78  fred_through_2026_11.csv
```

## Terms

FRED labels the series [Copyrighted: Citation required](https://fred.stlouisfed.org/legal/#copyright-citation-required). See the IMF's [Special Terms for Statistical Data](https://www.imf.org/en/about/copyright-and-terms), including Primary Commodity Prices. Preserve accuracy and attribution, communicate the terms to other users, disclose transformations and consult the IMF about commercial reuse. The two source files retain original values. Differences, fitted predictions, error measures and budget scenarios are project calculations. No endorsement by the IMF or FRED is implied.
