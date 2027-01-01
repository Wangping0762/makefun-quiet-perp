"""Quiet Perp Momentum: a small long-or-flat perpetuals book for predicted.gg.

The score punishes variance hard (MPPM gamma=10) and one liquidation scores
at the floor, so this book stays tiny: at most about a tenth of equity in
BTC/ETH perpetuals, long or flat, no shorts, no leverage beyond the cash
already in the account. Orders go out in small slices and every race order
is tagged mf1.<commit8>.<n> as the bounty requires.

Runs on the entrant's machine against https://api.predicted.gg with
CT_API_KEY in the environment. It never prints the key.
"""
import json
import os
import time
import urllib.request

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
COMMIT8 = os.environ.get("MF_COMMIT8", "00000000")
TARGETS = {"BTC-PERP.HYPERLIQUID": 0.06, "ETH-PERP.HYPERLIQUID": 0.04}
SLICE = 0.01
DRIFT_BAND = 0.006


def call(path, payload=None, key=""):
    req = urllib.request.Request(
        API + path,
        data=None if payload is None else json.dumps(payload).encode(),
        method="GET" if payload is None else "POST",
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "quiet-perp-momentum",
            "Authorization": "Bearer " + key,
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def main() -> None:
    key = os.environ["CT_API_KEY"]
    counter = int(os.environ.get("MF_COUNTER_START", "1"))
    while True:
        account = call("/v1/account", key=key)
        equity = float(account.get("equity") or 0)
        positions = call("/v1/positions", key=key)
        rows = positions if isinstance(positions, list) else positions.get("positions", [])
        held = {r.get("symbol"): float(r.get("market_value") or 0) for r in rows}
        if equity > 0:
            for symbol, target in TARGETS.items():
                want = target * equity
                have = held.get(symbol, 0.0)
                if want - have > DRIFT_BAND * equity:
                    notional = min(want - have, SLICE * equity)
                    order = {
                        "client_order_id": f"mf1.{COMMIT8}.{counter}",
                        "symbol": symbol,
                        "asset_class": "crypto",
                        "side": "buy",
                        "type": "market",
                        "notional": f"{notional:.2f}",
                        "time_in_force": "day",
                    }
                    counter += 1
                    print("order", order["client_order_id"], symbol, order["notional"])
                    print(call("/v1/orders", order, key))
        time.sleep(3600)


if __name__ == "__main__":
    main()
