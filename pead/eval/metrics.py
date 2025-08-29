from __future__ import annotations
import pandas as pd, numpy as np
from scipy import stats
import matplotlib.pyplot as plt

def summarize_metrics(deciles: pd.DataFrame, perf: pd.DataFrame, ls_curve: pd.Series, returns: pd.DataFrame) -> dict:
    ev = deciles.copy(); ev['date'] = pd.to_datetime(ev['date']).dt.normalize()
    r = returns.drop(columns=[c for c in ['MKT'] if c in returns.columns])
    ics = []
    for d, g in ev.groupby('date'):
        tickers = g['ticker'].tolist(); sue = g['sue'].values
        try:
            ret = r.loc[d + pd.tseries.offsets.BDay(1), tickers].values
        except KeyError:
            continue
        m = ~np.isnan(ret)
        if m.sum() >= 3:
            ics.append(stats.spearmanr(sue[m], ret[m]).correlation)
    ic_mean = float(np.nanmean(ics)) if ics else float('nan')
    ls = perf['ls'].dropna().values
    tstat = float(np.nanmean(ls) / (np.nanstd(ls, ddof=1)/np.sqrt(max(1,len(ls))))) if len(ls)>1 else float('nan')

    if 'MKT' in returns.columns:
        import statsmodels.api as sm
        df = pd.DataFrame({'y': perf['ls'], 'm': returns['MKT']}).dropna()
        if len(df) > 30:
            X = sm.add_constant(df['m']); model = sm.OLS(df['y'], X).fit()
            alpha = float(model.params['const']); alpha_t = float(model.tvalues['const']); beta = float(model.params['m'])
        else: alpha = alpha_t = beta = float('nan')
    else: alpha = alpha_t = beta = float('nan')

    ann = 252.0
    sharpe = float(np.nanmean(ls)*np.sqrt(ann) / (np.nanstd(ls, ddof=1)+1e-12)) if len(ls)>1 else float('nan')
    return {'ic_spearman_mean': ic_mean, 'ls_tstat': tstat, 'alpha_daily': alpha, 'alpha_t': alpha_t, 'beta_to_mkt': beta, 'sharpe_annualized': sharpe}

def plot_deciles(decile_curves: dict, outpath):
    plt.figure()
    for d in sorted(decile_curves.keys()):
        plt.plot(decile_curves[d].index, decile_curves[d].values, label=f"D{d}")
    plt.title("Decile cumulative returns"); plt.legend(ncol=2, fontsize=8)
    plt.tight_layout(); plt.savefig(outpath, dpi=150); plt.close()

def plot_ls(ls_curve: pd.Series, outpath):
    plt.figure(); plt.plot(ls_curve.index, ls_curve.values)
    plt.title("Long–Short cumulative return")
    plt.tight_layout(); plt.savefig(outpath, dpi=150); plt.close()
