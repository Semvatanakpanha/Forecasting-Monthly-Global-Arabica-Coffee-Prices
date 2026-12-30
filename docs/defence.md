# Presentation and individual defence | Group 2

## Personal portfolio demonstration

Use the [updated deck with notes](portfolio-slides.pptx) and [interactive study](https://sem-vatanakpanha-portfolio.vercel.app/projects/coffee). Credit the group’s A3 work and describe the use of AI in the README.

1. Select **1Y**, then inspect January 2027. The log model adjusts once and assumes no drift. The median stays at 316.50 cents/lb; uncertainty increases as new shocks accumulate.
2. Set the January order to 10,000 lb. Explain why a $31,650 median can still leave a buyer short of cash. The upper estimate is $39,280 before extras.
3. Switch between validation and test at one month. Explain the trade-off: the log model has slightly better RMSE, while naïve has lower MAE. The later comparison was made after seeing outcomes.
4. Select three months. Explain why 56 test targets are available: the December 2021 origin produces the first valid March 2022 forecast. Use notebook 05 to show how residual checks differ from interval coverage.

## Original four-model presentation

Use the speaker notes in [presentation.pptx](presentation.pptx). A possible 25-minute session is 10 minutes for slides, 4 for a live demo and 11 for individual questions. Adjust to the lecturer's confirmed timing. Each member should be able to explain the whole workflow and demonstrate their own verified work.

## Rehearse the demo

1. **Source and split.** Open notebook 01. Show 418 observations and the 300/60/58 split. Explain why there are two overlapping source files. The second adds November only after the evaluation cutoff.
2. **Leakage check.** In notebook 02 find `past = y.iloc[:i+1]`. Show where a whole path is predicted before retrieving the target price. Trace the first three-step test forecast in `results/test_predictions.csv`: December 2021 origin, March 2022 target, 268.33 forecast, 258.99 actual, error approximately −9.34 cents/lb. The inputs stop in December.
3. **Result.** Show the 3-month row of `results/model_comparison.csv` for naïve and ARIMA. Point out the MAE/RMSE trade-off. In notebook 03 show the August 2025 miss and the uncertainty check.
4. **Make a live change.** Open notebook 04, run the earlier cells, then change `pounds = 10_000` to `5_000`. January’s benchmark budget changes from USD 31,971.29 to USD 15,985.64. The forecast price stays fixed. Restore 10,000 and rerun the cell before saving. Calculations use unrounded values.
5. **Verify.** From the repository root run `python check_results.py`. The script uses only Python's standard library. It checks existing results; `python run_all.py` regenerates them with the installed requirements.

## Questions you should be ready to answer

**Who can use this?** A roaster can budget for green beans and compare quotes. The target is the monthly global Other Mild Arabica benchmark in US cents per pound. Local invoices can include quality premiums, freight and currency effects.

**Why is the dataset suitable?** The original file covers almost 35 years without missing months, including 25 complete training years. One month is the natural measurement interval. Price-only history cannot explain every shock.

**Why two horizons plus an intermediate step?** The original objectives were near-term purchasing and three-month planning. Reporting the second month fills the path. A three-month-ahead value is the third month's average price, not the mean of all three months.

**Why not shuffle?** A random split could let future observations influence a forecast of the past. The expanding origin only sees released history. Historical publication vintages are unavailable here, so this simulates monthly updates with a fixed snapshot.

**Why fewer three-step scores?** From December 2021, the first eligible three-step target is March 2022. The last is October 2026. That yields 56 three-step test errors versus 58 one-step errors.

**How does each model work?** Naïve repeats the last price; seasonal naïve repeats the target's value one year ago. SES combines the latest actual with the previous level, weighted by the fitted alpha. With alpha near one it behaves like naïve. ARIMA(1,1,0) uses one lag of price changes, one difference and zero moving-average terms. With no drift, next price is last price plus the fitted coefficient times the latest change.

**Why difference once?** The ADF level p-value of 0.0912 fails to reject a unit root at 5%. After differencing, p is below 0.0001. This supports modelling changes. The lag-1 correlation of changes is 0.218. Weak annual evidence gives little reason to add seasonal parameters.

**Can you reproduce the December estimate by hand?** Using rounded inputs: 319.7129 + 0.1781 × (319.7129 − 335.1427) ≈ 316.96. The longer horizons repeat 319.71 because their selected method is naïve.

**What are MAE, RMSE and bias?** Error is actual minus predicted. MAE averages the absolute misses. RMSE squares errors, averages them, then takes a square root, giving larger errors more influence. Bias averages signed errors. All three use cents/lb. A positive bias means average underforecasting.

**Why a different winner by horizon?** One-step ARIMA gives 6.06 validation MAE versus 6.30 for naïve. Three-step naïve gives 12.17 versus 12.61 for ARIMA. ARIMA's slightly better three-step RMSE (15.89 vs 15.97) matters if large losses dominate. The chosen primary criterion is absolute budget deviation.

**Does the test prove ARIMA beats every alternative?** No. It estimates the performance of the chosen procedure. We selected by validation and scored only those choices on test. The one-month test MAE was 15.90, a much larger error than validation suggested.

**What does Ljung–Box tell you?** The one-step test errors show no strong evidence of autocorrelation through lag 12 (p = 0.465). This cannot establish independence, constant variance or future reliability. Larger misses in 2025 matter even if their signs are hard to predict.

**Are these 95% prediction intervals?** We used the historical 95th percentile of absolute errors to form scenarios. The validation-based one-step range covered only 35 of 58 later observations. After evaluation the final ranges pool completed errors. They have no verified future coverage. Prices can fall outside them.

**Why mention December as a nowcast?** November's monthly average was released on 17 December. The index labels months, not information dates. A forecast for December made on 30 December estimates an ongoing month. January and February are future months.

**What would you improve?** Archive each release date and vintage, test adaptive uncertainty ranges and evaluate new information such as weather reports only when released before the origin. Reserve new future observations for independent assessment.

**What did you personally do?** Give a truthful example: point to a commit, explain what changed, show a numerical check and describe feedback from another member. Distinguish AI assistance from your own reasoning. Never claim a teammate's or assistant's work as your own.
