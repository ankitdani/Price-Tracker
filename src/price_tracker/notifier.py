import os
import smtplib
from email.message import EmailMessage

def send_price_drop_email(product_data: dict, old_price: float, to: str) -> None:
    user = os.getenv("GMAIL_USER")
    password = os.getenv("GMAIL_APP_PASSWORD")

    if not (user and password):
        raise RuntimeError("GMAIL_USER, GMAIL_APP_PASSWORD must be set")

    name = product_data["name"]
    new_price = product_data["price"]
    currency = product_data["currency"]
    url = product_data["url"]

    msg = EmailMessage()
    msg["Subject"] = f"Price drop: {name}"
    msg["From"] = user
    msg["To"] = to
    msg.set_content(
        f"{name}\n\n"
        f"Old price: {old_price} {currency}\n"
        f"New price: {new_price} {currency}\n\n"
        f"{url}"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(user, password)
        smtp.send_message(msg)