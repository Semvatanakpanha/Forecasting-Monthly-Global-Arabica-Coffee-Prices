"""Retrospective comparison. The original four-model evaluation remains separate."""
import json
import numpy as np
import pandas as pd
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import forecasting as base

OUT = base.OUT / 'extension'
HOLT = 'Damped Holt'
LOG_AR = 'Log-ARIMA(1,1,0)'
LOG_MA = 'Log-ARIMA(0,1,1)'
MODELS = (*base.MODELS, HOLT, LOG_AR, LOG_MA)
ORDERS = {LOG_AR: (1, 1, 0), LOG_MA: (0, 1, 1)}


def log_fit(history, model):
    # Use a derivative-free optimizer throughout for the log AR variant: the
    # default L-BFGS optimizer failed at the January 2017 origin.
    options = {'method': 'powell', 'maxiter': 500} if model == LOG_AR else {}
    fit = ARIMA(np.log(history.to_numpy()), order=ORDERS[model], trend='n').fit(method_kwargs=options)
    if not fit.mle_retvals['converged']:
        raise RuntimeError(f'{model} failed at {history.index[-1]}')
    return fit


def path(history, model):
    """Three steps from one history. A log-scale mean maps to a price median."""
    limits = np.full((3, 2), np.nan)
    if model in ORDERS:
        pred = log_fit(history, model).get_forecast(3)
        prices = np.exp(pred.predicted_mean)
        limits = np.exp(pred.conf_int(alpha=.05))
    elif model == HOLT:
        fit = ExponentialSmoothing(history.to_numpy(), trend='add', damped_trend=True,
                                   initialization_method='estimated').fit()
        if not fit.mle_retvals.success:
            raise RuntimeError(f'Damped Holt failed at {history.index[-1]}')
        prices = fit.forecast(3)
    else:
        prices = base.predict(history, model)
    if not np.isfinite(prices).all() or not (prices > 0).all():
        raise ValueError('Unexpected forecast')
    return prices, limits


def compare(series, first, candidates):
    start = series.index.get_loc(pd.Timestamp(first))
    rows = []
    for i in range(start-1, len(series)-1):
        history = series.iloc[:i+1]
        for name in candidates:
            point, limits = path(history, name)
            for h in base.HORIZONS:
                if i+h >= len(series):
                    continue
                rows.append((series.index[i], series.index[i+h], h, name, series.iloc[i+h],
                             point[h-1], *limits[h-1]))
    df = pd.DataFrame(rows, columns=['origin','target','h','model','actual','forecast','lower95','upper95'])
    df['error'] = df.actual - df.forecast
    for h in base.HORIZONS:
        for name in candidates:
            block = df[(df.h == h) & (df.model == name)]
            assert list(block.origin) == list(series.index[start-1:-h])
            assert list(block.target) == list(series.index[start+h-1:])
    return df


def summarize(frame):
    scores = base.scores(frame)
    with_limits = frame[frame.model.isin(ORDERS)].copy()
    assert (with_limits.lower95 < with_limits.forecast).all()
    assert (with_limits.forecast < with_limits.upper95).all()
    with_limits['hit'] = with_limits.actual.between(with_limits.lower95, with_limits.upper95)
    with_limits['width'] = with_limits.upper95 - with_limits.lower95
    ranges = with_limits.groupby(['h','model']).agg(hits=('hit','sum'), coverage=('hit','mean'),
                                                    avg_width=('width','mean')).reset_index()
    return scores.merge(ranges, on=['h','model'], how='left').sort_values(['h','RMSE'])


def diagnostics(train, name):
    fit = log_fit(train, name)
    resid = pd.Series(fit.resid[1:], index=train.index[1:], name='log_residual')
    # Discard the diffuse initial residual, correct for one estimated AR or MA term.
    tests = acorr_ljungbox(resid, lags=[12, 24], model_df=1, return_df=True)
    return resid, tests


def future(series, name):
    point, limits = path(series, name)
    origin = series.index[-1]
    return pd.DataFrame([dict(origin=origin, target=origin+pd.offsets.MonthBegin(h), h=h,
                              model=name, forecast=point[h-1], lower95=limits[h-1,0],
                              upper95=limits[h-1,1], unit='US cents/lb') for h in base.HORIZONS])


def records(df):
    return json.loads(df.to_json(orient='records', date_format='iso', double_precision=8))


def run():
    OUT.mkdir(exist_ok=True, parents=True)
    y = base.read_prices()
    dev = y.loc[:'2021-12']
    validation = compare(dev, '2017-01', MODELS)
    val_table = summarize(validation)
    # Reproduce the A3 comparison's primary criterion: one-step validation RMSE.
    choice = val_table[val_table.h == 1].iloc[0].model
    assert choice == LOG_MA, 'Review the historical study before changing the featured model.'
    test = compare(y, '2022-01', ['Naive', 'ARIMA(1,1,0)', choice])
    test_table = summarize(test)
    residuals, lb = diagnostics(dev.loc[:'2016-12'], choice)
    lb.to_csv(OUT/'residual_diagnostics.csv', index_label='lag')
    updated = base.read_prices(update=True)
    pd.testing.assert_series_equal(updated.iloc[:-1], y)
    forecasts = future(updated, choice)
    for filename, frame in [('validation_predictions',validation), ('test_predictions',test),
                            ('validation',val_table), ('test',test_table), ('forecasts',forecasts),
                            ('october_reconstruction',future(y, choice))]:
        frame.to_csv(OUT/(filename+'.csv'), index=False)
    data = dict(prices=[[d.strftime('%Y-%m'), round(float(p),6)] for d,p in updated.items()],
                forecast=records(forecasts), validation=records(val_table), test=records(test_table),
                selected=choice, lb=records(lb.rename_axis('lag').reset_index()))
    (OUT/'coffee.json').write_text(json.dumps(data, allow_nan=False,
                                separators=(',',':'))+'\n', encoding='utf-8')
    return val_table, test_table, forecasts, residuals, lb


if __name__ == '__main__':
    for table in run():
        if isinstance(table, pd.DataFrame):
            print(table.to_string(index=False))
