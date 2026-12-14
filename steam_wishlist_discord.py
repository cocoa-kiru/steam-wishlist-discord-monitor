import json
import os
import time
from pathlib import Path
import requests

# Save URL in environment variable within actual sesion of PowerShell.
# $env:DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/TU_ID/TU_TOKEN"

WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
WISHLIST_FILE = Path("wishlist_appids.json")
STATE_FILE = Path("notified_wishlist_deals.json")
MIN_SAVINGS_PCT = 40.0
USER_AGENT = "SteamWishlistDiscordMonitor/1.0 (personal-it-ops-lab)"
SLEEP_BETWEEN_CALLS = 1.0


def load_wishlist_ids(path: Path) -> list[int]:
    raw = path.read_text(encoding="utf-8").strip()
    data = json.loads(raw) if raw.startswith("[") else [int(x) for x in raw.split(",") if x.strip()]
    return sorted(set(int(x) for x in data))


def load_state(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def save_state(path: Path, state: dict) -> None:
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")


def fetch_steam_deal(appid: int) -> dict | None:
    url = "https://www.cheapshark.com/api/1.0/deals"
    params = {"storeID": "1", "steamAppID": str(appid)}
    headers = {"User-Agent": USER_AGENT}

    for attempt in range(3):
        resp = requests.get(url, params=params, headers=headers, timeout=20)
        if resp.status_code == 429:
            retry_after = int(resp.headers.get("Retry-After", "5"))
            time.sleep(max(retry_after, 2))
            continue
        if resp.status_code >= 500:
            time.sleep(2 ** attempt)
            continue
        resp.raise_for_status()
        deals = resp.json()
        if not isinstance(deals, list):
            return None

        matching = [
            d for d in deals
            if str(d.get("steamAppID") or "").strip() == str(appid)
            and str(d.get("storeID") or "1").strip() == "1"
        ]
        if not matching:
            return None

        return max(matching, key=lambda d: float(d.get("savings") or 0.0))

    return None


def notify_discord(webhook_url: str, appid: int, deal: dict) -> bool:
    title = deal.get("title") or f"Steam App {appid}"
    savings = float(deal.get("savings") or 0.0)
    sale_price = deal.get("salePrice", "?")
    normal_price = deal.get("normalPrice", "?")
    deal_id = deal.get("dealID", "")
    deal_url = (
        f"https://www.cheapshark.com/redirect?dealID={deal_id}"
        if deal_id
        else f"https://store.steampowered.com/app/{appid}/"
    )

    payload = {
        "content": (
            f"**Wishlist Steam deal ({savings:.0f}% OFF):** {title} (`{appid}`)\n"
            f"Actual price: **${sale_price} USD** (before: ${normal_price} USD)\n"
            f"Link: {deal_url}"
        )
    }
    resp = requests.post(webhook_url, json=payload, timeout=15)
    return resp.status_code in (200, 204)


def main() -> None:
    if not WEBHOOK_URL:
        raise RuntimeError("Environment variable DISCORD_WEBHOOK_URL is not defined.")
    if not WISHLIST_FILE.exists():
        raise FileNotFoundError(f"{WISHLIST_FILE} not found.")

    force_notify = os.environ.get("FORCE_NOTIFY", "").strip().lower() in ("1", "true", "yes")
    app_ids = load_wishlist_ids(WISHLIST_FILE)
    state = load_state(STATE_FILE)
    sent_count = 0

    for appid in app_ids:
        deal = fetch_steam_deal(appid)
        time.sleep(SLEEP_BETWEEN_CALLS)
        if not deal:
            continue

        savings = float(deal.get("savings") or 0.0)
        deal_id = str(deal.get("dealID") or "")
        sale_price = str(deal.get("salePrice") or "")
        dedup_key = f"{deal_id}:{sale_price}"

        should_notify = savings >= MIN_SAVINGS_PCT and (
            force_notify or state.get(str(appid)) != dedup_key
        )
        if should_notify:
            if notify_discord(WEBHOOK_URL, appid, deal):
                state[str(appid)] = dedup_key
                sent_count += 1

    save_state(STATE_FILE, state)
    print(f"Wishlist checked: {len(app_ids)} games | Notifications sent: {sent_count}")
    

if __name__ == "__main__":
    main()