# Steam Wishlist Deals Monitor (Discord Webhook)

A Python script that periodically checks active Steam discounts for a list of `AppID`s via the CheapShark REST API and sends notifications to a Discord channel through a Webhook, avoiding duplicate alerts. The Steam information is retrieved here: https://store.steampowered.com/dynamicstore/userdata/

## Features
- **Strict store and app filtering:** Validates `storeID=1` (Steam) and exact `steamAppID` matches to prevent unrelated game or storefront results.
- **Rate-limit and error handling:** Adds a configurable delay between requests and retries with backoff on HTTP `429` and `5xx` responses.
- **Alert deduplication:** Stores `dealID:salePrice` per `AppID` in `notified_wishlist_deals.json` so unchanged deals are not re-sent.
- **Cloud automation:** Scheduled to run via GitHub Actions on Tuesdays, Thursdays, and Saturdays at 14:30 ART (17:30 UTC).

## Project Structure
- `steam_wishlist_discord.py`: Main monitor script.
- `notified_wishlist_deals.json`: Persisted state of already notified deals.
- `requirements.txt`: Python dependencies (`requests`).
- `.github/workflows/steam-wishlist-deals.yml`: Scheduled GitHub Actions workflow.

## Local Setup and Usage (Windows PowerShell)
1. Create and activate a virtual environment, then install dependencies:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt