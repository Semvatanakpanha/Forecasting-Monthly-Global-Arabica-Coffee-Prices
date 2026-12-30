# Checkpoint 1 (A3.1) — Project Proposal

## 1. Project & Team
- **Group:** Group 2 (`G02`)
- **Members:** Hak Chhayvann, Phat Vandet, You Phatyuth, Mat Rosavy, Sem Vatanakpanha
- **Title:** Forecasting Monthly Global Arabica Coffee Prices for Roaster Procurement Planning
- **Category:** Finance and economics
- **Repository URL:** https://github.com/chhayvannhak/Forecasting-Monthly-Global-Arabica-Coffee-Prices
- **Topic status at Checkpoint 1:** Pending lecturer approval. This document records the initial plan. The [README](../README.md) describes the final analysis.

## 2. Forecasting Problem & Decision Context
- **Intended user:** Procurement managers at coffee roasteries, café chains, and green-bean import firms.
- **Practical decision:** Timing bulk green-bean purchases, setting 1- to 3-month raw-material budgets, and deciding when to lock in forward purchase contracts.
- **Why forecasting matters:** Arabica coffee prices experience substantial multi-month swings driven by harvest cycles and weather shocks. Reliable short-horizon forecasts provide an objective quantitative input for purchasing and inventory planning alongside supplier quotes and crop reports.

## 3. Target, Frequency & Horizon
- **Target variable & unit:** Monthly global benchmark price of Other Mild Arabica coffee (`PCOFFOTMUSDM`) in **U.S. Cents per Pound (`US cents/lb`)**, not seasonally adjusted.
- **Time index & frequency:** Monthly calendar index (`MS`, first day of each month).
- **Forecast horizon:** `h = 1` month ahead (primary purchasing horizon) and `h = 3` months ahead (quarterly cost planning).

## 4. Dataset Suitability & Split Protection
- **Source:** IMF Primary Commodity Price System via FRED (https://fred.stlouisfed.org/series/PCOFFOTMUSDM, accessed 15 December 2026).
- **Coverage & quality:** `418` consecutive monthly observations (`1992-01` to `2026-10`) with **0 missing months**, **0 nulls**, **0 duplicates**, and **0 invalid values**.
- **Chronological split (reserved before target EDA):**
  - **Train:** `1992-01` to `2016-12` (`300` months / `25` complete annual cycles, `71.8%`)
  - **Validation:** `2017-01` to `2021-12` (`60` months / `5` complete annual cycles, `14.4%`)
  - **Test (untouched):** `2022-01` to `2026-10` (`58` months, `13.9%`)

## 5. Exploratory Findings & Baseline Forecast
- **Training EDA (`1992–2016`):** Prices range from `50.83` to `300.48 US cents/lb` (`mean = 131.62`, `SD = 54.88`), with multi-year cycles, spikes in `1994`, `1997` and `2011`, and weak calendar-month seasonality. At 5%, the ADF test fails to reject a unit root in levels (`stat = -2.6086, p = 0.0912`) and rejects it in first differences (`stat = -6.6488, p < 0.0001`).
- **Initial baseline (`h = 1` on `2017–2021` Validation):**
  - **Naïve (`y_{t-1}`):** `MAE = 6.30 US cents/lb`, `RMSE = 8.06 US cents/lb`
  - **Seasonal Naïve (`y_{t-12}`):** `MAE = 24.56 US cents/lb`, `RMSE = 33.55 US cents/lb`
  - Month-to-month persistence dominates annual seasonal repetition, motivating Simple Exponential Smoothing (SES), Holt's linear trend / ETS, and differenced ARIMA (`d = 1`) models in Checkpoint 2.
- **Limitations:** Univariate history alone cannot anticipate sudden frost/drought supply shocks or currency shifts, so forecasts support routine budgeting rather than guaranteeing turning points.

## 6. Team Roles & Next Steps
- **Hak Chhayvann:** GitHub repository setup, project integration, and `README.md`.
- **Phat Vandet:** Problem definition, decision framing, and `docs/project_proposal.md`.
- **You Phatyuth:** Dataset retrieval, provenance verification, and `data/README.md`.
- **Mat Rosavy:** Data-quality audit, chronological split reservation, and training EDA + stationarity tests in `notebooks/01_data_exploration.ipynb`.
- **Sem Vatanakpanha:** 1-month-ahead Naïve and Seasonal Naïve baseline implementation and validation comparison in `notebooks/01_data_exploration.ipynb`.
