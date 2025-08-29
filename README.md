# PEAD Mini — Post-Earnings Announcement Drift Backtester  
*A minimal but powerful prototype for analyzing earnings announcement drift using Standardized Unexpected Earnings (SUE).*

---

## 📊 Example Results (Demo Data)

Running in **demo mode** with synthetic data produces the following results:

### Decile Portfolios
Stocks are sorted each day into deciles (D1 = lowest earnings surprise, D10 = highest).  
We see a clear drift: D10 rises steadily, while D1 underperforms.

[![Decile cumulative returns](https://raw.githubusercontent.com/mcravi8/PEAD-mini-demo/refs/heads/main/pead/cli/outputs/decile_perf.png)

---

### Long–Short Portfolio (D10 − D1)
A simple **long top decile (D10) / short bottom decile (D1)** strategy.  
This captures the post-earnings drift anomaly, producing a steadily rising equity curve.

![Long–Short cumulative return](https://raw.githubusercontent.com/mcravi8/PEAD-mini-demo/refs/heads/main/pead/cli/outputs/ls_cum.png)

---

### 📈 Performance Metrics (from `pead_summary.json`)

| Metric              | Value     | Interpretation |
|----------------------|----------:|----------------|
| IC (Spearman)       | **0.0447** | Earnings surprise (SUE) is positively correlated with future returns. |
| t-stat (Long–Short) | **5.52**   | Strong statistical significance (above 2 is usually meaningful). |
| Daily Alpha         | **+0.13%** | On average, the long–short earns +0.13% per day before costs. |
| Alpha t-stat        | **5.79**   | Confirms alpha is statistically reliable. |
| Beta to Market      | **-0.22**  | Market-neutral behavior (slightly negative beta). |
| Sharpe (Annualized) | **2.56**   | Very strong risk-adjusted performance (demo data, no costs). |

---

⚠️ **Note**: Results above use **synthetic demo data**
---

## 🔄 Switching to WRDS Data
If you have WRDS access (CRSP + IBES), run:

```bash
python -m pead.cli.run --mode wrds --start 2015-01-01 --end 2023-12-31 --hold_days 20
