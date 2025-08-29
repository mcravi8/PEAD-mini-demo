from __future__ import annotations
from typing import Tuple
import pandas as pd
import os

def try_load_wrds(start: str|None, end: str|None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    try:
        import wrds
    except ImportError:
        raise RuntimeError("wrds package not installed. Enable WRDS deps in requirements.txt.")
    db = wrds.Connection(wrds_username=os.getenv("WRDS_USERNAME", None))
    start = start or "2015-01-01"; end = end or "2024-12-31"
    sql_ibes = f"""
        with s as (
            select ticker, anndats, meanest, stdev, fpi, measure
            from ibes.us_summary
            where measure='EPS' and fpi='QTR' and anndats between '{start}' and '{end}'
        ),
        a as (
            select ticker, anndats, value as actual
            from ibes.us_actual
            where measure='EPS' and fpi='QTR' and anndats between '{start}' and '{end}'
        )
        select coalesce(a.ticker, s.ticker) as ticker,
               coalesce(a.anndats, s.anndats)::date as anndate,
               s.meanest, s.stdev, a.actual
        from s full join a on (s.ticker=a.ticker and s.anndats=a.anndats)
        where s.meanest is not null and s.stdev is not null and a.actual is not null
    """
    ibes = db.raw_sql(sql_ibes, date_cols=['anndate'])
    ibes['sue'] = (ibes['actual'] - ibes['meanest']) / ibes['stdev']
    events = ibes[['anndate','ticker','sue']].rename(columns={'anndate':'date'}).dropna()
    events['sector'] = 'UNKNOWN'
    sql_crsp = f"""
        select date, ticker, ret
        from crsp.dsf
        where date between '{start}' and '{end}'
          and ticker in (select distinct ticker from ibes.us_summary)
    """
    crsp = db.raw_sql(sql_crsp, date_cols=['date'])
    returns = crsp.pivot(index='date', columns='ticker', values='ret').sort_index().fillna(0.0)
    sql_mkt = f"""
        select date, vwretd as mkt
        from crsp.dsi
        where date between '{start}' and '{end}'
    """
    mkt = db.raw_sql(sql_mkt, date_cols=['date']).set_index('date').sort_index()
    returns['MKT'] = mkt['mkt'].reindex(returns.index).fillna(0.0)
    return events, returns
