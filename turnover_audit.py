"""Audit recorded trade turnover and reconcile cash against a supplied starting NAV and fees."""
import argparse
import json
import math
import sys
from datetime import date
from decimal import Decimal, InvalidOperation

def num(x):
    if isinstance(x, bool) or x is None:
        raise ValueError("expected a finite number")
    try:
        d = Decimal(str(x))
    except (InvalidOperation, ValueError):
        raise ValueError(f"invalid number: {x!r}") from None
    if not d.is_finite():
        raise ValueError("expected a finite number")
    return d

def iso(s):
    if not isinstance(s, str):
        raise ValueError("expected ISO calendar date (YYYY-MM-DD)")
    d = date.fromisoformat(s)
    if d.isoformat() != s:
        raise ValueError("expected ISO calendar date (YYYY-MM-DD)")
    return d

def unique_keys(mapping):
    out = {}
    for k, v in mapping:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k}")
        out[k] = v
    return out

def analyze(data):
    nav=num(data["starting_nav"]);opening_cash=num(data["starting_cash"]);end=num(data["actual_ending_cash"])
    external=num(data.get("net_external_cashflow",0))
    if nav<=0 or not 0<=opening_cash<=nav:raise ValueError("positive starting NAV and starting cash in [0,NAV] required")
    tolerance=num(data.get("cash_tolerance",".01"))
    if tolerance<0:raise ValueError("nonnegative cash tolerance required")
    buys=sells=fees=Decimal(0);ids=set();per_asset={}
    for row in data["trades"]:
        ident=row["id"];asset=row["asset"];side=row["side"].lower()
        if not isinstance(ident,str) or not ident or ident in ids or not isinstance(asset,str) or not asset:
            raise ValueError("unique trade IDs and nonempty asset IDs required")
        ids.add(ident); amount=num(row["notional"]);fee=num(row.get("fee",0))
        if amount<=0 or fee<0:raise ValueError("positive notional and nonnegative fee required")
        a=per_asset.setdefault(asset,{"buys":Decimal(0),"sells":Decimal(0),"fees":Decimal(0)})
        if side=="buy":buys+=amount;a["buys"]+=amount
        elif side=="sell":sells+=amount;a["sells"]+=amount
        else:raise ValueError("side must be buy or sell")
        fees+=fee;a["fees"]+=fee
    expected=opening_cash+external+sells-buys-fees
    residual=end-expected
    return {"gross_buys":buys,"gross_sells":sells,"fees":fees,"gross_trade_notional":buys+sells,
            "gross_turnover_over_start_nav":(buys+sells)/nav,
            "half_gross_turnover_over_start_nav":(buys+sells)/nav/2,
            "lesser_side_turnover_over_start_nav":min(buys,sells)/nav,
            "expected_ending_cash":expected,"actual_ending_cash":end,"cash_residual":residual,
            "cash_reconciles":abs(residual)<=tolerance,
            "ending_cash_negative":expected<0,"per_asset":per_asset}

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.strip())
    p.add_argument("input", help="JSON path, or - for stdin")
    args = p.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, object_pairs_hook=unique_keys)
        else:
            with open(args.input, encoding="utf-8") as f:
                data = json.load(f, object_pairs_hook=unique_keys)
        result = analyze(data)
        print(json.dumps(result, indent=2, sort_keys=True, default=str, allow_nan=False))
        return 0
    except (ValueError, KeyError, TypeError, AttributeError, IndexError, ArithmeticError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
