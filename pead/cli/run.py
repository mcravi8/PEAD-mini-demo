from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from pead.data.demo import load_demo
from pead.data.wrds_io import try_load_wrds
from pead.signals.sue import assign_deciles_daily
from pead.backtest.core import run_pead_backtest
from pead.eval.metrics import summarize_metrics, plot_deciles, plot_ls

def main():
    ap = argparse.ArgumentParser(description="PEAD Mini — demo or WRDS mode")
    ap.add_argument('--mode', choices=['demo','wrds'], required=True)
    ap.add_argument('--start', type=str, default=None)
    ap.add_argument('--end', type=str, default=None)
    ap.add_argument('--hold_days', type=int, default=20)
    ap.add_argument('--sector_neutral', action='store_true')
    args = ap.parse_args()

    outdir = Path("outputs"); outdir.mkdir(exist_ok=True)

    if args.mode == 'demo':
        events, returns = load_demo()
    else:
        try:
            events, returns = try_load_wrds(args.start, args.end)
        except Exception as e:
            print(f"[WRDS ERROR] {e}\nTip: Use --mode demo first, or set WRDS credentials.")
            sys.exit(1)

    deciles = assign_deciles_daily(events, n_deciles=10)
    perf, ls_curve, dec_curves = run_pead_backtest(deciles, returns, hold_days=args.hold_days, sector_neutral=args.sector_neutral)

    summary = summarize_metrics(deciles, perf, ls_curve, returns)
    (outdir/'pead_summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))

    try:
        plot_deciles(dec_curves, outdir/'decile_perf.png')
        plot_ls(ls_curve, outdir/'ls_cum.png')
    except Exception:
        pass

if __name__ == '__main__':
    main()
