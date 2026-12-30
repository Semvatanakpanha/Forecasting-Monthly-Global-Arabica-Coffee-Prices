"""Charts for the notebooks, report and presentation."""
import matplotlib.pyplot as plt
import matplotlib.dates as dates
import numpy as np
from statsmodels.graphics.tsaplots import plot_acf
from forecasting import FIG, MODELS, selected_errors

INK, GREEN, GOLD, RED = '#18362f', '#007b69', '#b77924', '#b24732'
COLORS = dict(zip(MODELS, [INK, GOLD, '#4871a4', GREEN]))


def save(fig, name):
    for ax in fig.axes:
        ax.spines[['right', 'top', 'left']].set_visible(False)
        ax.spines['bottom'].set_color('#ced8d3')
        ax.tick_params(length=0, pad=7, labelcolor=INK)
        ax.set_axisbelow(True)
        ax.grid(axis='y', color='#e0e8e4')
    fig.tight_layout(pad=1.4)
    fig.savefig(FIG / name, dpi=165, facecolor='white')
    plt.show()
    plt.close(fig)


def comparison(table):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for ax, metric in zip(axes, ['MAE', 'RMSE']):
        for i, name in enumerate(MODELS):
            values = table[table.model == name].sort_values('h')[metric]
            ax.bar(np.arange(3)+(i-1.5)*.19, values, .18, label=name, color=COLORS[name])
        ax.set_xticks(range(3), ['1 month', '2 months', '3 months'])
        ax.set_title('Validation '+metric, color=INK, loc='left', weight='bold')
        ax.set_ylabel('US cents/lb')
        ax.set_ylim(0, 45)
        ax.legend(frameon=False, ncol=2, fontsize=9, loc='upper left')
    save(fig, '02_comparison.png')


def tracking(rows, winners, stage):
    fig, axes = plt.subplots(2, 1, figsize=(11, 5.5))
    selected = selected_errors(rows, winners)
    for ax, h in zip(axes, [1, 3]):
        f = selected[selected.h == h]
        ax.plot(f.target, f.actual, color=INK, lw=2, label='Observed')
        ax.plot(f.target, f.forecast, '--', color=RED, lw=1.8, label=winners[h])
        ax.set_title(f'{stage}  /  {h} month{"s" if h>1 else ""} ahead', loc='left',
                     weight='bold', color=INK)
        ax.set_ylabel('US cents/lb')
        ax.legend(frameon=False, ncol=2, loc='upper left')
        ax.xaxis.set_major_formatter(dates.DateFormatter('%b %Y'))
    save(fig, '02_validation.png' if stage == 'Validation' else '03_test.png')


def diagnostics(test):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), gridspec_kw={'width_ratios':[1.6, 1, 1]})
    f = test[test.h == 1]
    axes[0].axhline(0, color=INK, lw=.8)
    axes[0].bar(f.target, f.error, width=22, color=np.where(f.error >= 0, RED, GREEN))
    axes[0].set_title('Actual minus forecast')
    axes[0].xaxis.set_major_locator(dates.YearLocator())
    axes[0].xaxis.set_major_formatter(dates.DateFormatter('%Y'))
    axes[0].set_ylabel('US cents/lb')
    axes[1].hist(f.error, bins=10, color=GREEN, edgecolor='white')
    axes[1].set_title('Error distribution')
    axes[1].set_xlabel('US cents/lb')
    axes[1].set_ylabel('Months')
    plot_acf(f.error, lags=12, zero=False, ax=axes[2], title='Error autocorrelation')
    axes[2].set_xlabel('Lag (months)')
    axes[2].set_ylim(-.65, .65)
    save(fig, '03_one_step_errors.png')


def outlook(y, fc):
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(y.tail(22), lw=2.2, color=INK, label='Observed monthly price')
    ax.axvline(y.index[-1], ls=':', lw=1, color=INK)
    ax.errorbar(fc.target, fc.forecast, yerr=fc.upper_reference-fc.forecast, fmt='o',
                color=RED, capsize=6, elinewidth=2, label='Forecast and historical error range')
    ax.set_title('Arabica benchmark  /  November 2026 observation cutoff', color=INK,
                 loc='left', weight='bold')
    ax.set_ylabel('US cents/lb')
    ax.xaxis.set_major_locator(dates.MonthLocator(bymonth=[2,5,8,11]))
    ax.xaxis.set_major_formatter(dates.DateFormatter('%b %Y'))
    ax.legend(frameon=False, loc='upper left', ncol=2, fontsize=9)
    ax.margins(y=.23)
    save(fig, '04_outlook.png')
