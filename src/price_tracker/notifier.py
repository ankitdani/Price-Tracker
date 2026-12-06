import os
import smtplib
from email.message import EmailMessage

def send_price_drop_email(product_data: dict, old_price: float) -> None:
    user = os.getenv("GMAIL_USER")
    password = os.getenv("GMAIL_APP_PASSWORD")
    to = os.getenv("ALERT_TO")

    if not (user and password and to):
        raise RuntimeError("GMAIL_USER, GMAIL_APP_PASSWORD and ALERT_TO must be sent")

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