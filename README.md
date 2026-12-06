# Price Tracker

A price tracker for online store products that sends an email when a price drops.

## Features

- **Add products from a dashboard:** a Streamlit app takes a product URL and an email address. The URL and email are validated before the product is saved.
- **Price scraping:** Firecrawl extracts each product's name, price, currency and image from its page.
- **Price history:** every price check is stored in PostgreSQL (Supabase), and the dashboard shows each product's current price, image and a price history chart.
- **Scheduled checks:** a GitHub Actions workflow checks every product's price twice a day, at 03:35 and 15:35 UTC (09:05 AM and 09:05 PM IST). It can also be started manually.
- **Price drop emails:** when a new price is lower than the last recorded price, an email is sent through Gmail SMTP to every address subscribed to that product. The email shows the old price, the new price and the product link.
- **Multiple subscribers:** several email addresses can subscribe to the same product.
- **10-product limit:** at most 10 products are tracked. Adding an 11th removes the oldest product along with its price history and email subscriptions.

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
| `src/price_tracker/database.py` | SQLAlchemy models (`products`, `price_history`, `alerts`), queries and the 10-product limit |
| `src/price_tracker/check_prices.py` | Scheduled job: scrapes every product, saves the price, emails subscribers on a drop |
| `src/price_tracker/notifier.py` | Sends price drop emails through Gmail SMTP |
| `src/price_tracker/utils.py` | URL validation |
| `.github/workflows/check_prices.yml` | GitHub Actions schedule for the price check |

## Database

| Table | Contents |
|---|---|
| `products` | Tracked product URLs and when each was added |
| `price_history` | One row per price check: name, price, currency, image URL and timestamp |
| `alerts` | Email addresses subscribed to each product |

## Deployment

| Part | Hosted on | Details |
|---|---|---|
| Dashboard | Streamlit Community Cloud | Deployed from the `main` branch with `src/price_tracker/ui.py` as the entry point on Python 3.12. It redeploys automatically on every push to `main`. |
| Price checks | GitHub Actions | The `Price Checker` workflow runs on an `ubuntu-latest` runner, installs dependencies with `uv sync --locked`, and runs `python -m price_tracker.check_prices`. |
| Database | Supabase (PostgreSQL) | Shared by the dashboard and the price checks. Tables are created automatically by SQLAlchemy on startup. |
| Email | Gmail SMTP | Alerts are sent from a dedicated Gmail account using an app password over SSL (`smtp.gmail.com:465`). |

Credentials are kept out of the repository:

- **GitHub Actions secrets:** `POSTGRES_URL`, `FIRECRAWL_API_KEY`, `GMAIL_USER`, `GMAIL_APP_PASSWORD`
- **Streamlit Cloud secrets:** `POSTGRES_URL`, `FIRECRAWL_API_KEY`
- **Local development:** a `.env` file, which git ignores

## Tech stack

Python 3.12, uv, Streamlit, Plotly, pandas, SQLAlchemy, PostgreSQL (Supabase), Firecrawl, Pydantic, Gmail SMTP and GitHub Actions.
