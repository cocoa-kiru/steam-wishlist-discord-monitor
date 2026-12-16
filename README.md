# Steam Wishlist Deals Monitor (Discord Webhook)

A stateless Python script that checks active Steam discounts for a list of `AppID`s via the CheapShark REST API, sends individual alerts to a Discord channel through a Webhook, and posts a final summary table with the notified games.

## Features
- **Strict store and app filtering:** Validates `storeID=1` (Steam) and exact `steamAppID` matches to avoid unrelated results.
- **Rate-limit and error handling:** Uses request delays, timeouts, and retries on HTTP `429` and `5xx` responses, plus status logging on failed Discord webhook calls.
- **Stateless alerts + summary table:** Evaluates matching deals against `MIN_SAVINGS_PCT` on each run and posts a closing summary (`Game`, `Original Price`, `Discount Proce`, `% OFF`) when notifications are sent.
- **Scheduled GitHub Actions execution:** Runs automatically on Tuesdays, Thursdays, and Saturdays at 14:30 ART (17:30 UTC, `cron: "30 17 * * 2,4,6"`), and supports manual runs via `workflow_dispatch`.

## Project Structure
- `steam_wishlist_discord.py`: Main monitor script and Discord summary sender.
- `wishlist_appids.json`: Input list of Steam `AppID`s to check.
- `requirements.txt`: Python dependencies (`requests`).
- `.github/workflows/steam-wishlist-deals.yml`: Scheduled GitHub Actions workflow.

## Local Setup and Usage (Windows PowerShell)
1. Create and activate a virtual environment, then install dependencies:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
