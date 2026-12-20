import os
import smtplib

import requests
from bs4 import BeautifulSoup

from helpers import speak


def send_email(body):
    sender = os.environ.get("JARVIS_EMAIL", "").strip()
    password = os.environ.get("JARVIS_EMAIL_PASSWORD", "").strip()
    recipient = os.environ.get("JARVIS_EMAIL_TO", "").strip()
    if not sender or not password or not recipient:
        speak("Email is not configured, so I will only read the price.")
        return

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.ehlo()
    server.starttls()
    server.login(sender, password)
    content = f"Subject: Price check\n\n{body}"
    server.sendmail(sender, recipient, content)
    server.close()


def check_price(url):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }
    page = requests.get(url, headers=headers, timeout=20)
    page.raise_for_status()
    soup = BeautifulSoup(page.content, "html.parser")

    title_node = soup.find(id="productTitle")
    title = title_node.get_text(strip=True) if title_node else "Amazon product"

    price_node = soup.select_one("span.a-price span.a-offscreen")
    if price_node is None:
        speak("I could not read the Amazon price. The product page may be blocking the request.")
        return

    price_text = price_node.get_text(strip=True)
    speak(f"{title}. The price is {price_text}.")
    send_email(f"{title}\n{price_text}\n{url}")


if __name__ == "__main__":
    product_url = os.environ.get(
        "JARVIS_AMAZON_URL",
        "https://www.amazon.in/dp/B07SZ243VZ",
    )
    try:
        check_price(product_url)
    except Exception as error:
        print("Amazon price check failed:", error)
        speak("Sorry, I could not check the Amazon price.")
