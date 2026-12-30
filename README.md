# Arabica Index · Forecasting monthly global Arabica coffee prices

**[Open the live dashboard](https://sem-vatanakpanha-portfolio.vercel.app/arabica)** · [Project history](https://sem-vatanakpanha-portfolio.vercel.app/projects/coffee) · [Research report](docs/research.pdf) · [Slides](docs/portfolio-slides.pdf) · [PowerPoint with notes](docs/portfolio-slides.pptx) · [Notebook 05](notebooks/05_portfolio_study.ipynb)

**Sem Vatanakpanha** · A personal extension of the Royal University of Phnom Penh TSA301 Group 2 project. Explore 419 monthly prices, export any chart range, compare models and calculate a purchasing budget. This is a dated case study using data through November 2026.

## Portfolio edition · 30 December 2026

For **10,000 lb in January 2027**, the model gives a median benchmark cost of **$31,650**. The upper estimate is **$39,280** before freight and local premiums. The model uses the last unexpected change in log price once. With no drift, each future month has the same median, while the uncertainty grows.

| Month | Median (US cents/lb) | 95% prediction interval |
|---|---:|---:|
| December 2026 (nowcast) | 316.50 | 275.45–363.67 |
| January 2027 | 316.50 | 255.02–392.80 |
| February 2027 | 316.50 | 241.13–415.44 |

The team’s `coffee-forecasting-A3.zip` motivated the additional damped Holt and log-ARIMA models, one-step RMSE selection, training residual checks and prediction intervals. This implementation compares **seven models** at three horizons and uses matching origins from December 2021 onward for the later comparisons. Because the later outcomes had already been seen, these results are **retrospective**. The [original four-model study](https://github.com/Semvatanakpanha/Forecasting-Monthly-Global-Arabica-Coffee-Prices/tree/1a5c68b94234e122091c155fbdff58e07312aff5) remains in the repository.

Log-ARIMA(0,1,1) led on one-month validation RMSE (7.73). In the later period its one-month RMSE was 20.94 versus 21.00 for naïve, but naïve had lower MAE (15.54 versus 15.88). The log model’s nominal 95% interval covered 54/58 prices, with mean width 79.20 cents/lb. Every miss was above the upper bound.

![Observed prices against one-month log-ARIMA forecasts and model intervals](results/extension/intervals.png)

[Model code](notebooks/extension.py) · [Validation](results/extension/validation.csv) · [Matched test](results/extension/test.csv) · [Forecast](results/extension/forecasts.csv) · [Training diagnostics](results/extension/residual_diagnostics.csv) · [Reproduce both studies](#reproduce)

## Original coursework · four models

**TSA301 · Royal University of Phnom Penh · DSE Year 3, M2 · Group 2**  
[Final report](docs/final_report.pdf) · [Slides](docs/presentation.pdf) · [PowerPoint with speaker notes](docs/presentation.pptx) · [Defence guide](docs/defence.md) · [Submission checklist](docs/checkpoint_checklist.md)

How much should a roaster budget for green coffee over the next three monthly observations? We forecast the global **Other Mild Arabica monthly average, in US cents per pound**. The main purchasing and planning horizons are one and three months; two months fills in the budget path. Each value is a single month's price.

### Original purchasing outlook as of 30 December 2026

The last published observation in our update was November 2026, at 319.71 cents/lb. December is already underway, so its estimate is a nowcast. Horizons count monthly observations from November. Actual planning lead time depends on publication dates.

| Target | Horizon | Method | Forecast | Historical error range |
|---|---:|---|---:|---:|
| Dec 2026 | 1 | ARIMA(1,1,0) | 316.96 | 281.58–352.35 |
| Jan 2027 | 2 | Naïve | 319.71 | 265.94–373.49 |
| Feb 2027 | 3 | Naïve | 319.71 | 254.35–385.07 |

![Monthly prices and forecast scenarios](results/figures/04_outlook.png)

**Example.** At 10,000 lb, January's forecast implies about **USD 31,971** before shipping and other adjustments. Its upper scenario implies **USD 37,349**. A buyer who cannot absorb that difference should seek current supplier quotes and consider splitting commitments. The global index excludes local price differentials, exchange rates and delivery costs.

The ranges use the 95th percentile of absolute historical forecast errors at each horizon. Ranges based on validation alone covered only 60–70% of test months. The displayed planning ranges pool validation and test errors **after** evaluation. Their future coverage is unknown. They are illustrative scenarios, with no guaranteed probability or maximum loss.

### Data and method

**Source:** International Monetary Fund, Primary Commodity Prices, *Global price of Coffee, Other Mild Arabica* [PCOFFOTMUSDM], via [FRED, Federal Reserve Bank of St. Louis](https://fred.stlouisfed.org/series/PCOFFOTMUSDM). [Data documentation, attribution, terms and retrieval](data/README.md).

The original 418 monthly observations from January 1992 through October 2026 have no gaps, duplicates or invalid prices. Retain spikes. Training prices show strong persistence (lag-1 correlation 0.979), with little annual repetition in differences (lag-12 correlation −0.031). First differencing is supported by the training ADF results.

| Stage | Reference months | Purpose |
|---|---|---|
| Training | Jan 1992–Dec 2016 | 300 months for exploration, configuration and initial fitting |
| Validation | Jan 2017–Dec 2021 | Compare all four methods on 60, 59 and 58 targets |
| Test | Jan 2022–Oct 2026 | Evaluate the fixed choices on 58, 57 and 56 targets |
| Forecast update | Nov 2026 | Add one newly released value after evaluation; 419 months total |

At each origin, issue all three steps before adding the next observed month. Histories expand from January 1992. A December 2021 origin can forecast March 2022 without January or February actuals. Longer horizons have fewer scored targets because the first origin is the month before each split and all targets must stay inside it. The exercise uses historical monthly observations with an assumed update after release; revised historical data and variable publication delays limit real-time conclusions.

### Original validation and selection

Choose separately by horizon using MAE, then RMSE to 0.01 cent/lb, then simplicity. Absolute error translates directly to dollar deviations at fixed volume. RMSE gives extra weight to large misses. Cells show **MAE / RMSE** in US cents/lb.

| Method | 1 month | 2 months | 3 months |
|---|---:|---:|---:|
| Naïve | 6.30 / 8.06 | **10.25 / 13.09** | **12.17 / 15.97** |
| Seasonal naïve | 24.56 / 33.55 | 24.58 / 33.69 | 24.68 / 33.89 |
| Simple exponential smoothing (SES) | 6.30 / 8.06 | 10.25 / 13.09 | 12.17 / 15.97 |
| ARIMA(1,1,0), no drift | **6.06 / 7.80** | 10.51 / 13.10 | 12.61 / 15.89 |

ARIMA models the next change using the last change. It reduces one-step validation MAE by 3.9% relative to naïve. SES estimates a weight close to one, effectively repeating the last price. Naïve has a smaller three-month MAE than ARIMA despite a slightly higher RMSE. The model order and horizon choices remain fixed throughout testing.

### Original held-out performance

| Horizon | Method | Test MAE | Test RMSE | Mean actual − forecast | Validation range coverage |
|---|---|---:|---:|---:|---:|
| 1 | ARIMA(1,1,0) | 15.90 | 21.08 | +0.92 | 35/58 |
| 2 | Naïve | 24.34 | 31.52 | +2.21 | 39/57 |
| 3 | Naïve | 31.72 | 39.06 | +3.69 | 39/56 |

![Test observations and forecasts](results/figures/03_test.png)

The August 2025 one-month forecast missed a rebound by 59.51 cents/lb, or about USD 5,951 on 10,000 lb. One-step errors show no strong evidence of autocorrelation at 12 lags (Ljung–Box p = 0.465), yet the magnitude of errors changed substantially. Weather surprises, supply disruptions and currency changes are absent from the inputs. Future work could test volatility-sensitive ranges with time-stamped releases and fresh unseen months.

## Reproduce

Tested on Windows with Python 3.14.4. Extract the folder, open a terminal at the level of this README and run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_all.py
.\.venv\Scripts\python.exe check_results.py
```

On Linux/macOS substitute `.venv/bin/python` for the Windows interpreter path. The two CSVs are included; no API key or download is needed for analysis. To use the interactive notebooks, run `.\.venv\Scripts\python.exe -m notebook` and follow the order below. Each notebook starts in a new kernel. `run_all.py` rewrites notebook outputs, CSVs and plots; the report and slides are static summaries of this run.

1. [Data quality, EDA and baselines](notebooks/01_data_exploration.ipynb)
2. [Implementation, validation and model choice](notebooks/02_models_and_validation.ipynb)
3. [Final evaluation and diagnostics](notebooks/03_final_evaluation.ipynb)
4. [Updated forecast and order budget](notebooks/04_future_forecast.ipynb)
5. [Portfolio extension: seven candidates, matched comparisons and model intervals](notebooks/05_portfolio_study.ipynb)

Notebook 05 writes `results/extension/`, including [coffee.json](results/extension/coffee.json), the data snapshot used by the interactive project in my Next.js portfolio. Review the dates, narrative and documents before updating the portfolio snapshot.

For the dashboard, run `python notebooks/export_demo.py` after notebook 05. It refits all seven models at every monthly cutoff from December 2021 to November 2026 using only observations through that cutoff. [replay.json](results/extension/replay.json) includes three steps per model even when the actual price is unknown. This exploratory replay is separate from the matched three-model comparison. The demo uses precomputed forecasts; saved order estimates stay in the visitor’s browser.

[Forecasting functions](notebooks/forecasting.py) · [Chart code](notebooks/charts.py) · [Comparison](results/model_comparison.csv) · [Validation predictions](results/validation_predictions.csv) · [Test predictions](results/test_predictions.csv) · [Test scores](results/test_metrics.csv) · [October reconstruction](results/october_reconstruction.csv) · [Updated forecasts](results/forecasts.csv)

## Group 2

| Member | GitHub per group record | Initial responsibility |
|---|---|---|
| Hak Chhayvann | [@chhayvannhak](https://github.com/chhayvannhak) | Repository and integration |
| Phat Vandet | Unconfirmed | Problem and procurement decision |
| You Phatyuth | Unconfirmed | Data provenance and schema |
| Mat Rosavy | Unconfirmed | Timestamp audit, split and training EDA |
| Sem Vatanakpanha | [@Semvatanakpanha](https://github.com/Semvatanakpanha) | Baselines and validation figures |

[Proposal](docs/project_proposal.md) · [Contributions and review record](docs/team_contributions.md)

## References and AI assistance

- IMF via FRED, cited above. [IMF reuse terms](https://www.imf.org/en/about/copyright-and-terms).
- Hyndman & Athanasopoulos, [Forecasting: Principles and Practice, 3rd ed.](https://otexts.com/fpp3/toolbox.html), especially accuracy and time series cross-validation.
- Statsmodels: [ARIMA](https://www.statsmodels.org/stable/generated/statsmodels.tsa.arima.model.ARIMA.html), [smoothing](https://www.statsmodels.org/stable/examples/notebooks/generated/exponential_smoothing.html) and [Ljung–Box](https://www.statsmodels.org/stable/generated/statsmodels.stats.diagnostic.acorr_ljungbox.html).
- TSA301 M2 project guide v5 and Final Project Completion Workshop, RUPP.
- Artwork adapted and recolored from [Köhler’s Medizinal-Pflanzen, plate 189](https://commons.wikimedia.org/wiki/File:Coffea_arabica_-_K%C3%B6hler%E2%80%93s_Medizinal-Pflanzen-189_(cropped).jpg), public domain.
- The AI assistant also implemented and tested the portfolio website and the follow-up comparison, adapted the illustration and prepared the portfolio report and slides. The team’s additional methods are credited above. Team review of this extension has not been documented.
- The original group record acknowledged AI help with documentation and code checks. An OpenAI assistant also helped prepare and execute the extended modelling pipeline, retrieve the November update, verify outputs and draft the documentation, report, slides and defence materials. Students are responsible for reviewing, explaining and accurately attributing their work.
