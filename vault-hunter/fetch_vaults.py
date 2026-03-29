#!/usr/bin/env python3
"""
Fetch vault/pool data from Hyperliquid, Lighter, and Dipcoin.
Saves all vaults as a JSON file named by date under vault-hunter/data/.
"""

import json
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx

DATA_DIR = Path(__file__).parent / "data"
TIMEOUT = 30


def get_with_retry(url: str, max_retries: int = 5, **kwargs) -> httpx.Response:
    """GET request with exponential backoff on 429."""
    kwargs.setdefault("timeout", TIMEOUT)
    for attempt in range(max_retries):
        resp = httpx.get(url, **kwargs)
        if resp.status_code == 429:
            wait = min(2 ** attempt * 10, 300)  # 10s, 20s, 40s, 80s, 160s
            print(f"    Rate limited, retrying in {wait}s... (attempt {attempt + 1}/{max_retries})")
            time.sleep(wait)
            continue
        resp.raise_for_status()
        return resp
    resp.raise_for_status()
    return resp


def fetch_hyperliquid() -> list[dict]:
    """Fetch all vaults from Hyperliquid stats endpoint.

    Data source: GET https://stats-data.hyperliquid.xyz/Mainnet/vaults
    - Returns ~9,300+ vaults in a single ~14MB JSON response
    - Each vault contains pnls arrays for 4 periods: day, week, month, allTime
    - Official vaults identified by relationship.type: "parent" (HLP) or "child" (sub-strategies)
    - User vaults have relationship.type: "normal"
    """
    url = "https://stats-data.hyperliquid.xyz/Mainnet/vaults"
    resp = get_with_retry(url, timeout=60)

    raw = resp.json()

    vaults = []
    for v in raw:
        summary = v.get("summary", {})
        rel_type = summary.get("relationship", {}).get("type", "normal")
        vault_type = "official" if rel_type in ("parent", "child") else "user"

        # PnL by period: pnls is [[period, [cumulative_values]], ...]
        # Each period has ~11-15 sample points, last value is the latest cumulative PnL
        daily_pnl = None
        weekly_pnl = None
        monthly_pnl = None
        alltime_pnl = None
        pnls = v.get("pnls", [])
        for period, values in pnls:
            if values:
                val = float(values[-1])
                if period == "day":
                    daily_pnl = val
                elif period == "week":
                    weekly_pnl = val
                elif period == "month":
                    monthly_pnl = val
                elif period == "allTime":
                    alltime_pnl = val

        tvl = float(summary.get("tvl", 0))
        apr = v.get("apr", 0)
        if apr is None:
            apr = 0

        # Return % = pnl / tvl (skip if TVL < $100 to avoid noise from near-zero TVL)
        def calc_return(pnl):
            if pnl is not None and tvl >= 100:
                return round(pnl / tvl * 100, 4)
            return None

        # Vault age: createTimeMillis is epoch milliseconds
        create_ts = summary.get("createTimeMillis")
        age_days = None
        if create_ts:
            age_days = round((time.time() * 1000 - create_ts) / 86400000)

        vaults.append({
            "exchange": "hyperliquid",
            "type": vault_type,
            "name": summary.get("name", ""),
            "address": summary.get("vaultAddress", ""),
            "tvl": tvl,
            "daily_pnl": daily_pnl,
            "daily_return_pct": calc_return(daily_pnl),
            "weekly_pnl": weekly_pnl,
            "weekly_return_pct": calc_return(weekly_pnl),
            "monthly_pnl": monthly_pnl,
            "monthly_return_pct": calc_return(monthly_pnl),
            "alltime_pnl": alltime_pnl,
            "apr": round(apr * 100, 2) if apr else 0,
            "depositors": None,
            "age_days": age_days,
        })

    return vaults


def fetch_lighter() -> list[dict]:
    """Fetch all public pools from Lighter DEX.

    Data source: GET https://mainnet.zklighter.elliot.ai/api/v1/publicPoolsMetadata
    - Params: filter (protocol/user/all), index (descending cursor, start high), limit (max 100)
    - Pool account indices start at ~281474976710654 and go downward
    - Protocol pools: LLP (main market-making), XLP (experimental)
    - Daily PnL: derived from APY (the /pnl endpoint has strict rate limits: 60 req/min)
    - Docs: https://apidocs.lighter.xyz/reference/publicpoolsmetadata
    """
    base = "https://mainnet.zklighter.elliot.ai/api/v1"
    max_index = 281474976710655
    vaults = []

    for filter_type, vault_type in [("protocol", "official"), ("user", "user")]:
        offset = max_index
        while True:
            url = f"{base}/publicPoolsMetadata?filter={filter_type}&index={offset}&limit=100"
            resp = get_with_retry(url)
            pools = resp.json().get("public_pools", [])
            if not pools:
                break

            for p in pools:
                tvl = float(p.get("total_asset_value", 0))
                apy = p.get("annual_percentage_yield", 0) or 0

                # Vault age: created_at is epoch seconds
                created_at = p.get("created_at")
                age_days = None
                if created_at:
                    age_days = round((time.time() - created_at) / 86400)

                vaults.append({
                    "exchange": "lighter",
                    "type": vault_type,
                    "name": p.get("name", ""),
                    "address": str(p.get("account_index", "")),
                    "tvl": tvl,
                    "daily_pnl": None,
                    "daily_return_pct": None,
                    "weekly_pnl": None,
                    "weekly_return_pct": None,
                    "monthly_pnl": None,
                    "monthly_return_pct": None,
                    "alltime_pnl": None,
                    "apr": round(apy, 2),
                    "depositors": None,
                    "sharpe_ratio": p.get("sharpe_ratio"),
                    "operator_fee": p.get("operator_fee"),
                    "age_days": age_days,
                })

            # Paginate: next page starts from min account_index - 1
            min_idx = min(p["account_index"] for p in pools)
            if min_idx <= 0 or len(pools) < 100:
                break
            offset = min_idx

    # Derive daily return from APY (Lighter /pnl endpoint has strict rate limits)
    for v in vaults:
        apy = v["apr"]
        tvl = v["tvl"]
        if apy and tvl >= 100:
            daily_return_pct = round(apy / 365, 4)
            v["daily_return_pct"] = daily_return_pct
            v["daily_pnl"] = round(tvl * daily_return_pct / 100, 2)

    return vaults


def fetch_dipcoin_pnl_curve(vault_id: str, time_range: str, headers: dict) -> list[dict]:
    """Fetch PnL curve for a specific Dipcoin vault.

    Data source: GET https://gray-api.dipcoin.io/api/perp-vault-api/public/vaults/pnl-curve
    - Params: vaultId, timeRange (24h / 7d / 30d / all)
    - Returns array of {time, pnl} data points (pnl in 18-decimal)
    - Discovered via browser network inspection on https://www.dipcoin.io/vaults
    """
    url = (
        f"https://gray-api.dipcoin.io/api/perp-vault-api/public/vaults/pnl-curve"
        f"?vaultId={vault_id}&timeRange={time_range}"
    )
    try:
        resp = get_with_retry(url, headers=headers)
        body = resp.json()
        return body.get("data", [])
    except Exception:
        return []


def fetch_dipcoin() -> list[dict]:
    """Fetch all vaults from Dipcoin.

    Data sources:
    1. Vault list: GET https://gray-api.dipcoin.io/api/perp-vault-api/public/vaults
       - Returns all vaults with basic info, TVL, APR, depositors
       - Includes vaultPnlCurveVOList (default 7-day PnL curve)
       - All numeric values use 18-decimal precision (divide by 1e18)
       - APR uses 16-decimal precision (divide by 1e16 to get percentage)
       - vaultType: 0 = user-created, 1 = official
    2. PnL curve: GET .../public/vaults/pnl-curve?vaultId=<id>&timeRange=<range>
       - timeRange: 24h, 7d, 30d, all
       - Returns detailed PnL curve for the specified period
    - Docs: https://dipcoin-doc.gitbook.io/dipcoin/vaults/overview
    """
    url = "https://gray-api.dipcoin.io/api/perp-vault-api/public/vaults"
    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0",
    }
    resp = get_with_retry(url, headers=headers)
    body = resp.json()
    raw = body.get("data", [])

    # Official vaults identified by vaultType=1 or known name keywords
    official_keywords = ["DLP", "DipCoin Liquidity Provider", "Official"]

    vaults = []
    for v in raw:
        name = v.get("name", "")
        vault_type_code = v.get("vaultType", 0)
        vault_type = "official" if vault_type_code == 1 or any(kw in name for kw in official_keywords) else "user"
        vault_id = v.get("vaultId", "")

        # Dipcoin uses 18-decimal values
        tvl_raw = v.get("tvl", "0")
        tvl = float(tvl_raw) / 1e18

        apr_raw = v.get("apr", "0")
        apr = float(apr_raw) / 1e16  # Convert to percentage

        depositors_raw = v.get("currentDepositors", "0")
        depositors = int(float(depositors_raw) / 1e18)

        # --- Daily PnL from default 7-day curve in list response ---
        daily_pnl = None
        daily_return_pct = None
        curve_7d = v.get("vaultPnlCurveVOList", [])
        if len(curve_7d) >= 2:
            prev_pnl = float(curve_7d[-2].get("pnl", 0)) / 1e18
            last_pnl = float(curve_7d[-1].get("pnl", 0)) / 1e18
            daily_pnl = round(last_pnl - prev_pnl, 2)
            if tvl >= 100:
                daily_return_pct = round(daily_pnl / tvl * 100, 4)

        # --- Weekly PnL from 7-day curve (first to last point) ---
        weekly_pnl = None
        weekly_return_pct = None
        if len(curve_7d) >= 2:
            first_pnl = float(curve_7d[0].get("pnl", 0)) / 1e18
            last_pnl = float(curve_7d[-1].get("pnl", 0)) / 1e18
            weekly_pnl = round(last_pnl - first_pnl, 2)
            if tvl >= 100:
                weekly_return_pct = round(weekly_pnl / tvl * 100, 4)

        # --- Monthly PnL from 30-day curve (separate API call) ---
        monthly_pnl = None
        monthly_return_pct = None
        curve_30d = fetch_dipcoin_pnl_curve(vault_id, "30d", headers)
        if len(curve_30d) >= 2:
            first_pnl = float(curve_30d[0].get("pnl", 0)) / 1e18
            last_pnl = float(curve_30d[-1].get("pnl", 0)) / 1e18
            monthly_pnl = round(last_pnl - first_pnl, 2)
            if tvl >= 100:
                monthly_return_pct = round(monthly_pnl / tvl * 100, 4)

        # --- All-time PnL from all-time curve (separate API call) ---
        alltime_pnl = None
        curve_all = fetch_dipcoin_pnl_curve(vault_id, "all", headers)
        if len(curve_all) >= 2:
            first_pnl = float(curve_all[0].get("pnl", 0)) / 1e18
            last_pnl = float(curve_all[-1].get("pnl", 0)) / 1e18
            alltime_pnl = round(last_pnl - first_pnl, 2)

        # Vault age: "age" field is already in days from the API
        age_days = v.get("age")

        vaults.append({
            "exchange": "dipcoin",
            "type": vault_type,
            "name": name,
            "address": vault_id,
            "tvl": round(tvl, 2),
            "daily_pnl": daily_pnl,
            "daily_return_pct": daily_return_pct,
            "weekly_pnl": weekly_pnl,
            "weekly_return_pct": weekly_return_pct,
            "monthly_pnl": monthly_pnl,
            "monthly_return_pct": monthly_return_pct,
            "alltime_pnl": alltime_pnl,
            "apr": round(apr, 2),
            "depositors": depositors,
            "age_days": age_days,
        })

    return vaults


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")

    all_vaults = []

    print("Fetching Hyperliquid vaults...")
    try:
        hl_vaults = fetch_hyperliquid()
        all_vaults.extend(hl_vaults)
        print(f"  -> {len(hl_vaults)} vaults")
    except Exception as e:
        print(f"  -> Error: {e}")

    print("Fetching Lighter pools...")
    try:
        lt_vaults = fetch_lighter()
        all_vaults.extend(lt_vaults)
        print(f"  -> {len(lt_vaults)} pools")
    except Exception as e:
        print(f"  -> Error: {e}")

    print("Fetching Dipcoin vaults...")
    try:
        dc_vaults = fetch_dipcoin()
        all_vaults.extend(dc_vaults)
        print(f"  -> {len(dc_vaults)} vaults")
    except Exception as e:
        print(f"  -> Error: {e}")

    # Sort by daily_return_pct descending (None values at the end)
    all_vaults.sort(
        key=lambda x: (x["daily_return_pct"] is not None, x["daily_return_pct"] or 0),
        reverse=True,
    )

    output = {
        "date": date_str,
        "fetched_at": now.isoformat(),
        "total_count": len(all_vaults),
        "by_exchange": {
            "hyperliquid": sum(1 for v in all_vaults if v["exchange"] == "hyperliquid"),
            "lighter": sum(1 for v in all_vaults if v["exchange"] == "lighter"),
            "dipcoin": sum(1 for v in all_vaults if v["exchange"] == "dipcoin"),
        },
        "vaults": all_vaults,
    }

    out_path = DATA_DIR / f"{date_str}.json"
    out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False))
    print(f"\nSaved {len(all_vaults)} vaults to {out_path}")


if __name__ == "__main__":
    main()
