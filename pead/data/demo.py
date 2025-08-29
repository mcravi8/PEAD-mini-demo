from __future__ import annotations
import pandas as pd
from pathlib import Path

# Robust path resolution: project root = parents[2]
BASE_DIR = Path(__file__).resolve().parents[2]

def load_demo():
    events = pd.read_csv(BASE_DIR / 'sample_data' / 'demo_events.csv', parse_dates=['date'])
    returns = pd.read_csv(BASE_DIR / 'sample_data' / 'demo_returns.csv', parse_dates=['date']).set_index('date').sort_index()
    return events, returns
