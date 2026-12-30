"""Create the interactive forecast replay, separate from the formal comparison."""
import json
import math

import pandas as pd

import forecasting as base
from extension import MODELS, ORDERS, OUT, path


def run():
    series = base.read_prices(update=True)
    # The slider includes historical and partial paths, even without actuals.
    first = series.index.get_loc('2021-12-01')
    replay = {}
    for i in range(first, len(series)):
        history = series.iloc[:i+1]
        origin = history.index[-1].strftime('%Y-%m')
        replay[origin] = {}
        for name in MODELS:
            point, limits = path(history, name)
            steps = []
            for h, value in enumerate(point):
                row = {'forecast': round(float(value), 6)}
                if name in ORDERS:
                    low, high = limits[h]
                    assert 0 < low < value < high
                    row.update(lower=round(float(low), 6), upper=round(float(high), 6))
                steps.append(row)
            replay[origin][name] = steps

    for file in ['test_predictions', 'forecasts', 'october_reconstruction']:
        for r in pd.read_csv(OUT / (file + '.csv')).itertuples():
            step = replay[r.origin[:7]][r.model][r.h-1]
            assert math.isclose(step['forecast'], r.forecast, abs_tol=1e-6)
            if r.model in ORDERS:
                assert math.isclose(step['lower'], r.lower95, abs_tol=1e-6)
                assert math.isclose(step['upper'], r.upper95, abs_tol=1e-6)
    (OUT/'replay.json').write_text(json.dumps(replay, allow_nan=False, separators=(',', ':')) + '\n',
                                   encoding='utf-8')
    print(f'{len(replay)} origins, {len(MODELS)} models, 3 steps; matches the published forecasts.')


if __name__ == '__main__':
    run()
