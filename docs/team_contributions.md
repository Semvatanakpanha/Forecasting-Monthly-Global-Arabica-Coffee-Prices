# Team Contributions — Group 2 (`G02`)

## Checkpoint 1

[15 December project commit](https://github.com/chhayvannhak/Forecasting-Monthly-Global-Arabica-Coffee-Prices/commit/d6f71fd1af896a0dce6af9cd1b78358a97e8b494) by `@chhayvannhak`. This link documents the integrated group submission. Individual roles below come from the original team log.

| Date | Member | Task and Outcome | Evidence | Next Step (Checkpoint 2) |
|---|---|---|---|---|
| 2026-12-15 | Hak Chhayvann | Initialized repository structure, verified notebook execution, and authored `README.md` | [Repository](https://github.com/chhayvannhak/Forecasting-Monthly-Global-Arabica-Coffee-Prices) / `README.md` | Coordinate reproducible modelling pipeline |
| 2026-12-15 | Phat Vandet | Defined roaster procurement problem, target, horizon, and authored `docs/project_proposal.md` | `docs/project_proposal.md` | Document evaluation protocol & split rationale |
| 2026-12-15 | You Phatyuth | Sourced IMF/FRED `PCOFFOTMUSDM` series and documented provenance & schema in `data/README.md` | `data/README.md` & `data/raw/global_arabica_coffee_prices.csv` | Prepare clean train/validation data loader |
| 2026-12-15 | Mat Rosavy | Audited 418 monthly timestamps, reserved 2022–2026 test set, and created training EDA + ADF checks | `notebooks/01_data_exploration.ipynb` (Sections 1–4) | Residual & stationarity analysis for candidate models |
| 2026-12-15 | Sem Vatanakpanha | Implemented Naïve & Seasonal Naïve validation baselines (`h = 1`) and baseline comparison plot | `notebooks/01_data_exploration.ipynb` (Section 5) | Implement SES / exponential smoothing models |

## 30 December working files and review

AI-assisted work prepared for team review: extended rolling validation to three horizons, compared SES and ARIMA with both baselines, tested the selected procedures through October, and used the November release for the outlook. The new [validation table](../results/model_comparison.csv), [test results](../results/test_metrics.csv) and [forecast](../results/forecasts.csv) can be checked against the individual prediction files. The final report and slides summarize that run.

**Review topics:** Verify the difference between a reference month and a release date; trace a three-step forecast without intervening actuals; explain why the validation ranges undercovered; check the January budget arithmetic. These are proposed checks. Record the team's actual review and changes below.

| Date | Member / GitHub | Work completed and output | Review feedback and resolution | Commit or PR |
|---|---|---|---|---|
| | | | | |

Add one row per completed task. Link to the contributor's real commit, pull request or review comment. Record any unresolved issue, owner and next step. Keep the distinction between AI-assisted preparation, individual changes and group review.
