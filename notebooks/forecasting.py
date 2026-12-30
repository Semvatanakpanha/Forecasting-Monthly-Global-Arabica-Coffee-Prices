"""Monthly Arabica forecasts. All arrays are in US cents per pound."""
from pathlib import Path
import math
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import SimpleExpSmoothing
from statsmodels.tsa.arima.model import ARIMA

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data' / 'raw'
OUT = ROOT / 'results'
FIG = OUT / 'figures'
FIG.mkdir(parents=True, exist_ok=True)
MODELS = ('Naive', 'Seasonal naive', 'SES', 'ARIMA(1,1,0)')
HORIZONS = (1, 2, 3)


def read_prices(update=False):
    filename = 'fred_through_2026_11.csv' if update else 'global_arabica_coffee_prices.csv'
    frame = pd.read_csv(RAW / filename, parse_dates=['observation_date'])
    y = frame.set_index('observation_date')['PCOFFOTMUSDM'].astype(float)
    calendar = pd.date_range('1992-01', '2026-11' if update else '2026-10', freq='MS')
    if not y.index.equals(calendar) or not np.isfinite(y).all() or (y <= 0).any():
        raise ValueError('Check the source: dates must match the frozen monthly calendar and prices must be positive.')
    return y.asfreq('MS').rename('price')


def predict(history, name):
    """One origin, three forecasts. No actuals from within the forecast path."""
    y = np.asarray(history, dtype=float)
    if name == 'Naive':
        return np.repeat(y[-1], 3)
    if name == 'Seasonal naive':
        return y[-12:-9].copy()
    if name == 'SES':
        fit = SimpleExpSmoothing(y, initialization_method='estimated').fit(optimized=True)
        if not fit.mle_retvals.success:
            raise RuntimeError(f'SES failed to converge with {len(y)} observations')
    elif name == 'ARIMA(1,1,0)':
        fit = ARIMA(y, order=(1, 1, 0), trend='n').fit()
        if not fit.mle_retvals['converged']:
            raise RuntimeError(f'ARIMA failed to converge with {len(y)} observations')
    else:
        raise ValueError(name)
    return np.asarray(fit.forecast(3))


def backtest(y, first_target, methods):
    """Use expanding histories, with origins starting one month before the split."""
    start = y.index.get_loc(pd.Timestamp(first_target))
    rows = []
    for i in range(start - 1, len(y) - 1):
        past = y.iloc[:i+1]
        for name in dict.fromkeys(methods.values()):
            path = predict(past, name)
            for h in HORIZONS:
                if i+h >= len(y) or name != methods[h]:
                    continue
                rows.append((y.index[i], y.index[i+h], h, name, path[h-1], y.iloc[i+h]))
    f = pd.DataFrame(rows, columns=['origin', 'target', 'h', 'model', 'forecast', 'actual'])
    f['error'] = f.actual - f.forecast
    assert np.isfinite(f.error).all()
    assert (f.target.dt.to_period('M').astype(int) - f.origin.dt.to_period('M').astype(int) == f.h).all()
    assert not f.duplicated(['origin', 'h', 'model']).any()
    for h, name in methods.items():
        part = f[(f.h == h) & (f.model == name)]
        assert list(part.target) == list(y.index[start+h-1:])
    return f


def validation(y):
    # A separate run per candidate makes the validation information set explicit.
    dev = y.loc[:'2021-12']
    return pd.concat([backtest(dev, '2017-01', {h: name for h in HORIZONS})
                      for name in MODELS], ignore_index=True)


def scores(rows):
    result = []
    for (h, name), group in rows.groupby(['h', 'model'], sort=False):
        e = group.error
        result.append((h, name, len(e), e.abs().mean(), np.sqrt((e**2).mean()), e.mean()))
    return pd.DataFrame(result, columns=['h', 'model', 'n', 'MAE', 'RMSE', 'bias'])


def choose(rows):
    """MAE, then RMSE (both rounded to 0.01), then predeclared simplicity order."""
    table = scores(rows)
    ranked = (table.assign(mae_key=table.MAE.round(2), rmse_key=table.RMSE.round(2),
                           priority=table.model.map(MODELS.index))
              .sort_values(['h', 'mae_key', 'rmse_key', 'priority']))
    ranked['rank'] = ranked.groupby('h').cumcount()+1
    table = ranked.drop(columns=['mae_key', 'rmse_key', 'priority'])
    winners = table[table['rank'] == 1].set_index('h').model.to_dict()
    return table, winners


def selected_errors(rows, winners):
    return rows[rows.model == rows.h.map(winners)].copy()


def radius(errors):
    """Empirical 95th percentile of past absolute errors, with the higher order statistic."""
    ordered = np.sort(np.abs(errors))
    return ordered[math.ceil(0.95 * len(ordered))-1]


def evaluate(y, val):
    _, winners = choose(val)
    test = backtest(y.loc[:'2026-10'], '2022-01', winners)
    widths = selected_errors(val, winners).groupby('h').error.apply(radius)
    test['validation_radius'] = test.h.map(widths)
    test['covered'] = test.error.abs() <= test.validation_radius
    metrics = scores(test).merge(test.groupby('h').covered.mean().rename('coverage'), on='h')
    return test, metrics


def issue(y, val, test):
    """Use only completed past errors for the descriptive planning bands."""
    _, winners = choose(val)
    prior = pd.concat([selected_errors(val, winners), test], ignore_index=True)
    assert prior.target.max() <= y.index[-1]
    rows = []
    for h, name in winners.items():
        point = predict(y, name)[h-1]
        errors = prior[prior.h == h].error
        width = radius(errors)
        rows.append((y.index[-1], y.index[-1]+pd.offsets.MonthBegin(h), h, name,
                     point, point-width, point+width, len(errors), 'US cents/lb'))
    return pd.DataFrame(rows, columns=['origin', 'target', 'h', 'model', 'forecast',
                                      'lower_reference', 'upper_reference', 'past_errors', 'unit'])
