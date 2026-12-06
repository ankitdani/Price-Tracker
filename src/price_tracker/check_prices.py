from dotenv import load_dotenv
from price_tracker.database import Database
import os
from firecrawl import Firecrawl
from price_tracker.scraper import scrape_product
from price_tracker.notifier import send_price_drop_email

load_dotenv()

db = Database(os.getenv("POSTGRES_URL"))
app = Firecrawl()

def check_prices():
    products = db.get_all_products()
    for product in products:
        try:
            history = db.get_price_history(product.url)
            previous_price = history[0].price if history else None

            updated_product = scrape_product(product.url)
            db.add_price(updated_product)
            print(f"Added new price entry for {updated_product}")

            if previous_price is not None and updated_product["price"] < previous_price:
                for email in db.get_alert_emails(product.url):
                    try:
                        send_price_drop_email(updated_product, previous_price, email)
                        print(f"Sent price drop alert for {product.url} to {email}")
                    except Exception as e:
                        print(f"Failed to send email for {product.url}: {e}")
        except Exception as e:
            print(f"Error processing {product.url}: {e}")

if __name__ == "__main__":
    check_prices()