from __future__ import annotations
import pandas as pd
import numpy as np
from pandas.tseries.offsets import BDay
from typing import Tuple, Dict

def run_pead_backtest(deciles: pd.DataFrame,
                      returns: pd.DataFrame,
                      hold_days: int = 20,
                      sector_neutral: bool = True) -> Tuple[pd.DataFrame, pd.Series, dict]:
    """
    Costruisce portafogli a T+1 e tiene per 'hold_days'.
    Long = top decile; Short = bottom decile.
    Normalizza ogni giorno a 1$ long e 1$ short.
    """
    # Date in formato Timestamp normalizzato
    df = deciles.copy()
    df['date'] = pd.to_datetime(df['date']).dt.normalize()

    # Index delle returns come datetime normalizzato
    returns = returns.copy()
    returns.index = pd.to_datetime(returns.index).normalize()
    all_dates = returns.index

    # Mappa: decile -> { data_evento (Timestamp) : DataFrame[['ticker','sector']] }
    daily: Dict[int, Dict[pd.Timestamp, pd.DataFrame]] = {}
    for dec in sorted(df['decile'].unique()):
        sub = df[df['decile'] == dec][['date', 'ticker', 'sector']]
        groups = {}
        for k, g in sub.groupby('date'):
            # togli la colonna 'date' dal gruppo
            groups[pd.to_datetime(k).normalize()] = g.drop(columns=['date']).reset_index(drop=True)
        daily[dec] = groups

    cols = [c for c in returns.columns if c != 'MKT']
    pos_long = pd.DataFrame(0.0, index=all_dates, columns=cols)
    pos_short = pd.DataFrame(0.0, index=all_dates, columns=cols)

    def place_positions(target: pd.DataFrame, dec: int, sign: float):
        for evt_date, g in daily.get(dec, {}).items():
            # assicurati che sia Timestamp e parti da T+1
            evt_ts = pd.to_datetime(evt_date).normalize()
            start = evt_ts + BDay(1)

            # finestra di holding business-day
            idx = all_dates[(all_dates >= start) & (all_dates < start + BDay(hold_days))]
            if len(idx) == 0:
                continue

            # pesi: sector-neutral se >1 settore, altrimenti equal-weight
            if sector_neutral and 'sector' in g.columns and g['sector'].nunique() > 1:
                w = g.groupby('sector')['ticker'].transform(lambda x: 1.0/len(x))
                w = w - w.mean()
                if np.isclose(np.abs(w).sum(), 0):
                    w = pd.Series(1.0/len(g), index=g.index)
            else:
                w = pd.Series(1.0/len(g), index=g.index)

            for t, wt in zip(g['ticker'].tolist(), w):
                if t in target.columns:
                    target.loc[idx, t] += sign * float(wt)

    top = int(df['decile'].max())
    bot = int(df['decile'].min())
    place_positions(pos_long, top, +1.0)
    place_positions(pos_short, bot, +1.0)

    # normalizza a 1$ di esposizione per gamba
    def norm_rows(M: pd.DataFrame) -> pd.DataFrame:
        s = M.abs().sum(1)
        s = s.where(s != 0, np.nan)
        return M.div(s, axis=0).fillna(0.0)

    pos_long = norm_rows(pos_long)
    pos_short = norm_rows(pos_short)

    rets_only = returns[cols]
    pnl_long = (pos_long.shift(1) * rets_only).sum(1).fillna(0.0)
    pnl_short = -(pos_short.shift(1) * rets_only).sum(1).fillna(0.0)
    pnl_ls = pnl_long + pnl_short

    perf = pd.DataFrame({'long': pnl_long, 'short': pnl_short, 'ls': pnl_ls})
    ls_curve = (1.0 + perf['ls']).cumprod()

    # curve per tutti i decili (long-only, equal-weight, T+1)
    decile_curves = {}
    for dec in sorted(daily.keys()):
        tmp = pd.DataFrame(0.0, index=all_dates, columns=cols)
        for evt_date, g in daily[dec].items():
            evt_ts = pd.to_datetime(evt_date).normalize()
            start = evt_ts + BDay(1)
            idx = all_dates[(all_dates >= start) & (all_dates < start + BDay(hold_days))]
            if len(idx) == 0:
                continue
            w = pd.Series(1.0/len(g), index=g.index)
            for t, wt in zip(g['ticker'].tolist(), w):
                if t in tmp.columns:
                    tmp.loc[idx, t] += float(wt)
        tmp = norm_rows(tmp)
        pnl_d = (tmp.shift(1) * rets_only).sum(1).fillna(0.0)
        decile_curves[dec] = (1.0 + pnl_d).cumprod()

    return perf, ls_curve, decile_curves
