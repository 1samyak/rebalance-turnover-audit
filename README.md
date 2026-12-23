# Rebalance Turnover Audit

Check recorded rebalance turnover and reconcile cash on the same report. It is useful when a backtest, execution export or accounting process needs to explain what happened after a set of fills.

```sh
python turnover_audit.py example.json
```

The [example](example.json) starts with NAV 1,000 and cash 100, adds an external deposit of 50, sells 200, buys 270 and pays 2 in fees. Expected ending cash is 78, matching the supplied actual. [Full output](example-output.json):

| Convention | Turnover / starting NAV |
|---|---:|
| Gross buys + sells | 47% |
| Half gross | 23.5% |
| Lesser of buys and sells | 20% |

Different turnover definitions are deliberately kept separate. These are window calculations, not annual or regulatory fund turnover.

## Inputs

Supply starting_nav, starting_cash, actual_ending_cash and optionally net_external_cashflow, cash_tolerance (default 0.01). The trades array contains unique id, asset, side, positive notional and optional nonnegative fee. Starting cash must be between zero and starting NAV.

Expected cash = opening cash + net external flow + sales - buys - fees. Residual is actual minus expected. Look at cash_reconciles and ending_cash_negative as well as the per-asset details. The CLI succeeding does not mean the ledger reconciled.

Use recorded gross amounts in one currency and a window where those fills have settled. Include or separately account for dividends, interest, taxes and other cash events. It does not reconcile positions, market values, prices or place trades.

Python 3.10+, no dependencies; JSON file or - stdin. Decimal values are serialized as strings, invalid input exits 2.

```sh
python -m unittest -v
```

Fixtures are synthetic. No network calls or order placement; not investment, legal or tax advice.

[MIT License](LICENSE).
