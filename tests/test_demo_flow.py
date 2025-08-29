from pead.data.demo import load_demo
from pead.signals.sue import assign_deciles_daily
from pead.backtest.core import run_pead_backtest

def test_demo_flow():
    events, returns = load_demo()
    dec = assign_deciles_daily(events)
    perf, ls_curve, decile_curves = run_pead_backtest(dec, returns, hold_days=5, sector_neutral=True)
    assert 'ls' in perf.columns
