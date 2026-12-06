# Price Tracker

Track product prices from online stores and get an email when a price drops.

- Add a product URL and your email in a Streamlit dashboard.
- A scheduled GitHub Actions job scrapes each product's price twice a day and stores it in PostgreSQL.
- When a price is lower than the last recorded price, everyone subscribed to that product gets an email.
- The dashboard shows each product's current price and a price history chart.

## How it works

```
Streamlit UI ──add product + email──▶ PostgreSQL (Supabase) ◀──save price── GitHub Actions (cron)
     ▲                                     │                                 │
     └────────── price history ────────────┘                     scrape (Firecrawl) + email (Gmail SMTP)
```

| File | Purpose |
|---|---|
| `src/price_tracker/ui.py` | Streamlit dashboard: add products, subscribe an email, view price charts |
| `src/price_tracker/scraper.py` | Extracts name, price, currency and image from a product page using Firecrawl |
| `src/price_tracker/database.py` | SQLAlchemy models (`products`, `price_history`, `alerts`) and queries |
| `src/price_tracker/check_prices.py` | Scheduled job: scrape every product, save the price, email on a drop |
| `src/price_tracker/notifier.py` | Sends price drop emails through Gmail SMTP |
| `src/price_tracker/utils.py` | URL validation |
| `.github/workflows/check_prices.yml` | GitHub Actions schedule for the price check |

**Product limit:** at most 10 products are tracked (`MAX_PRODUCTS` in `database.py`). Adding an 11th removes the oldest product along with its price history and alerts.

## Requirements

- Python 3.12+ and [uv](https://docs.astral.sh/uv/)
- A PostgreSQL database, for example a free [Supabase](https://supabase.com) project
- A [Firecrawl](https://firecrawl.dev) API key
- A Gmail account with 2-Step Verification and an [app password](https://myaccount.google.com/apppasswords), used to send alerts. A separate Gmail account just for this app is recommended.

## Local setup

1. Install dependencies:
   ```
   uv sync
   ```
2. Create a `.env` file in the project root. It is ignored by git.
   ```
   POSTGRES_URL=postgresql://user:password@host:5432/postgres
   FIRECRAWL_API_KEY=fc-...
   GMAIL_USER=your-sender@gmail.com
   GMAIL_APP_PASSWORD=abcdefghijklmnop
   ```
   Enter the Gmail app password as 16 letters without spaces.
3. Start the dashboard:
   ```
   uv run streamlit run src/price_tracker/ui.py
   ```
4. Run a price check manually:
   ```
   uv run python -m price_tracker.check_prices
   ```

Tables are created automatically on first run.

## Scheduled price checks (GitHub Actions)

The workflow runs at **03:35 and 15:35 UTC** every day (09:05 AM and 09:05 PM IST). You can also start it from **Actions → Price Checker → Run workflow**.

Add these repository secrets under **Settings → Secrets and variables → Actions**:

- `POSTGRES_URL`
- `FIRECRAWL_API_KEY`
- `GMAIL_USER`
- `GMAIL_APP_PASSWORD`

To change the schedule, edit the `cron` line in `.github/workflows/check_prices.yml`. Times are in UTC. Avoid minute `0` and `30`, which are GitHub's busiest times.

GitHub runs scheduled workflows on a best-effort basis, so runs can be late or skipped. If scheduled runs don't appear, trigger the workflow from an external scheduler such as [cron-job.org](https://cron-job.org). Have it send a `POST` request to `https://api.github.com/repos/<owner>/<repo>/actions/workflows/check_prices.yml/dispatches` with the body `{"ref":"main"}`. Authenticate with a fine-grained token that has **Actions: Read and write** on this repository.

## Deploying the dashboard (Streamlit Community Cloud)

1. Go to [share.streamlit.io](https://share.streamlit.io) and create an app from this repository.
2. Set the main file path to `src/price_tracker/ui.py` and the Python version to 3.12.
3. Add the secrets in TOML format, with each value in double quotes:
   ```toml
   POSTGRES_URL = "postgresql://..."
   FIRECRAWL_API_KEY = "fc-..."
   ```

The app redeploys automatically when you push to `main`.

**Note:** anyone who can open the app can add products, which uses your Firecrawl credits and can push out your own products under the 10-product limit. They can also subscribe any email address, which makes your Gmail account send to it. Restrict who can view the app in its sharing settings unless you intend it to be public.

## Email delivery notes

- Gmail sending is limited to roughly 500 recipients per day.
- An email sent to the same address as `GMAIL_USER` may appear only in **Sent** or **All Mail**, not in the inbox. Use a different address for alerts.
- Forwarding or alias services may delay or filter alerts. If alerts don't arrive, check the sender account's **Sent** folder first.
