from __future__ import annotations
import pandas as pd
import numpy as np

def assign_deciles_daily(events: pd.DataFrame, n_deciles: int = 10) -> pd.DataFrame:
    """
    For each event date, compute deciles from SUE using percentile ranks.
    Robust when there are few names or many ties (avoids qcut duplicate-edge error).
    """
    df = events.copy()
    df['date'] = pd.to_datetime(df['date']).dt.normalize()
    df = df.dropna(subset=['sue'])

    # Percentile rank per date, then map to 1..n_deciles
    df['decile'] = df.groupby('date')['sue'].transform(
        lambda s: np.ceil(s.rank(method='first', pct=True) * n_deciles)
    ).clip(1, n_deciles).astype(int)

    return df
