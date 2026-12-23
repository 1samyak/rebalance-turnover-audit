# rebalance-turnover-audit

Audit recorded trade turnover and reconcile cash against a supplied starting NAV and fees.

This zero-dependency Python tool is designed for analysts, data engineers, and developers working with explicit, local finance data. It makes no network calls, does not place orders, and is not investment, legal or tax advice.

## Quick start

Python 3.10+; no package installation required.

```sh
git clone https://github.com/1samyak/rebalance-turnover-audit.git
cd rebalance-turnover-audit
python turnover_audit.py example.json
python -m unittest -v
```

Use `-` to read JSON from stdin. Successful output is JSON; malformed or unsupported input returns exit status 2 and a diagnostic to stderr. Decimal results are represented as strings to avoid float rounding.

## Input and output

```json
{
  "starting_nav": 1000,
  "starting_cash": 100,
  "net_external_cashflow": 50,
  "actual_ending_cash": 78,
  "trades": [
    {
      "id": "S",
      "asset": "A",
      "side": "sell",
      "notional": 200,
      "fee": 1
    },
    {
      "id": "B",
      "asset": "B",
      "side": "buy",
      "notional": 270,
      "fee": 1
    }
  ]
}
```

The included [example output](example-output.json) is generated from this synthetic fixture.

Input is a cash ledger for one rebalance window: positive starting NAV, starting cash, recorded signed-side gross notionals, explicit trade fees, net external deposits less withdrawals (optional), and actual ending cash. All amounts in the same currency; all trades assumed settled within this window. Cash expected = opening cash + external flows + sales − buys − fees. Report actual minus expected residual. Turnover conventions differ; this tool emits gross, half gross, and lesser-side notionals each divided by starting NAV, not regulatory or annual fund turnover. Trades should be actual recorded fills, not proposed orders. Dividends, interest, taxes and other cash activity must be handled separately; no position-size or market-value reconciliation is implied.

## License

MIT. See [LICENSE](LICENSE).
