"""Independent checks of exported dates, prices, counts, errors and summary statistics."""
import csv
from pathlib import Path
from math import sqrt, isclose
from statistics import mean

root = Path(__file__).resolve().parent


def read(path):
    with (root / path).open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def month(date):
    return 12*int(date[:4]) + int(date[5:7])


source = read('data/raw/fred_through_2026_11.csv')
assert source[:-1] == read('data/raw/global_arabica_coffee_prices.csv')
prices = {month(r['observation_date']): float(r['PCOFFOTMUSDM']) for r in source}
assert len(prices) == len(source) == 419
expected = {1:'ARIMA(1,1,0)', 2:'Naive', 3:'Naive'}
for stage, filename, first, last, count in [
        ('validation', 'model_comparison', '2016-12', '2021-12', 4),
        ('test', 'test_metrics', '2021-12', '2026-10', 1)]:
    predictions = read(f'results/{stage}_predictions.csv')
    metrics = read(f'results/{filename}.csv')
    assert len(metrics) == count*3
    assert len(predictions) == count*sum(month(last)-month(first)-i for i in range(3))
    for summary in metrics:
        h, name = int(summary['h']), summary['model']
        if summary.get('rank','1') == '1':
            assert name == expected[h]
        group = [p for p in predictions if int(p['h']) == h and p['model'] == name]
        assert [month(p['origin']) for p in group] == list(range(month(first), month(last)-h+1))
        errors = []
        for row in group:
            origin, target = month(row['origin']), month(row['target'])
            assert target == origin+h and isclose(prices[target], float(row['actual']))
            pred = float(row['forecast'])
            if name == 'Naive':
                assert isclose(pred, prices[origin])
            if name == 'Seasonal naive':
                assert isclose(pred, prices[target-12])
            errors.append(prices[target]-pred)
            assert isclose(errors[-1], float(row['error']), abs_tol=1e-9)
        assert int(summary['n']) == len(errors)
        assert isclose(mean(map(abs, errors)), float(summary['MAE']))
        assert isclose(sqrt(mean(e**2 for e in errors)), float(summary['RMSE']))
        assert isclose(mean(errors), float(summary['bias']))
        if stage == 'test':
            hits = [abs(e) <= float(row['validation_radius']) for e, row in zip(errors, group)]
            assert isclose(mean(hits), float(summary['coverage']))
    print(stage, len(predictions), 'aligned forecasts verified')
for name, cutoff in [('october_reconstruction', '2026-10'), ('forecasts', '2026-11')]:
    future = read(f'results/{name}.csv')
    assert len(future) == 3
    for h, row in enumerate(future, 1):
        assert month(row['origin']) == month(cutoff) and month(row['target']) == month(cutoff)+h
        assert int(row['h']) == h and row['model'] == expected[h]
        assert float(row['lower_reference']) <= float(row['forecast']) <= float(row['upper_reference'])
print('Both forecast cutoffs verified.')
