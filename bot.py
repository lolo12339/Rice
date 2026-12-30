"""Telegram Shop Bot — a small open-source shop auto-reply bot.

Built for small Facebook/Telegram sellers in Bangladesh: customers ask
about price, delivery and payment in Bangla, Roman Bangla or English,
and the bot answers instantly from your shop info and takes COD orders.

No third-party packages needed. Python 3.10+ standard library only.

Setup:
    1. Create a bot with @BotFather on Telegram and copy the token.
    2. export BOT_TOKEN="your-token"
       export ADMIN_ID="your-telegram-user-id"   (optional, for order alerts)
    3. Edit shop.json with your products, prices and delivery charges.
    4. python3 bot.py
"""

import json
import os
import re
import time
import urllib.request
from pathlib import Path

TOKEN = os.environ.get("BOT_TOKEN", "")
ADMIN_ID = os.environ.get("ADMIN_ID", "")
SHOP_FILE = Path(__file__).with_name("shop.json")
API = "https://api.telegram.org/bot{token}/{method}"

# Intent keywords in Bangla, Roman Bangla and English.
# Order matters: specific intents first, so "delivery charge koto"
# is a delivery question, not a price question.
INTENTS = {
    "delivery": ["ডেলিভারি", "delivery", "charge", "চার্জ", "কুরিয়ার", "courier"],
    "payment": ["পেমেন্ট", "payment", "বিকাশ", "bkash", "নগদ", "nagad", "cod", "ক্যাশ"],
    "order": ["অর্ডার", "order", "নিতে চাই", "nite chai", "কিনতে", "kinte", "nibo"],
    "price": ["দাম", "কত", "dam", "price", "koto", "cost"],
    "greeting": ["আসসালামু", "assalamualaikum", "hello", "hi", "হাই", "হ্যালো"],
}

PHONE_RE = re.compile(r"(?:\+?880|0)1[3-9]\d{8}")


def load_shop() -> dict:
    return json.loads(SHOP_FILE.read_text(encoding="utf-8"))


def detect_intent(text: str) -> str | None:
    low = text.lower()
    for intent, words in INTENTS.items():
        if any(w in low for w in words):
            return intent
    return None


def price_reply(shop: dict) -> str:
    lines = [f"• {p['name']} — ৳{p['price']}" for p in shop["products"]]
    return "আমাদের product গুলো:\n" + "\n".join(lines) + "\nকোনটা নিতে চান?"


def delivery_reply(shop: dict) -> str:
    d = shop["delivery"]
    return (
        f"ডেলিভারি চার্জ: ঢাকার ভিতরে ৳{d['inside_dhaka']}, "
        f"ঢাকার বাইরে ৳{d['outside_dhaka']}। "
        f"সময় লাগে {d['days']}।"
    )


def payment_reply(shop: dict) -> str:
    methods = ", ".join(shop["payment_methods"])
    return f"Payment করা যাবে: {methods}। Cash on Delivery-তে অগ্রিম টাকা লাগবে না।"


def greeting_reply(shop: dict) -> str:
    return f"আসসালামু আলাইকুম! {shop['name']}-এ স্বাগতম। দাম জানতে লিখুন: price"


def order_reply() -> str:
    return (
        "অর্ডার করতে আপনার নাম, মোবাইল নম্বর আর ঠিকানা লিখে পাঠান।\n"
        "যেমন: Rahim, 01712345678, Mirpur, Dhaka"
    )


def looks_like_order(text: str) -> bool:
    return bool(PHONE_RE.search(text.replace(" ", "").replace("-", "")))


def answer(text: str, shop: dict) -> str:
    """Return the reply for one customer message. Pure function, easy to test."""
    if looks_like_order(text):
        return "ধন্যবাদ! আপনার অর্ডার পেয়েছি। আমরা কল করে confirm করবো।"
    intent = detect_intent(text)
    if intent == "price":
        return price_reply(shop)
    if intent == "delivery":
        return delivery_reply(shop)
    if intent == "payment":
        return payment_reply(shop)
    if intent == "order":
        return order_reply()
    if intent == "greeting":
        return greeting_reply(shop)
    return "একটু অপেক্ষা করুন, দেখে জানাচ্ছি। দাম জানতে লিখুন: price"


def tg(method: str, **params) -> dict:
    data = json.dumps(params).encode()
    req = urllib.request.Request(
        API.format(token=TOKEN, method=method),
        data=data,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=35) as resp:
        return json.loads(resp.read())


def main() -> None:
    if not TOKEN:
        raise SystemExit("Set BOT_TOKEN first (get one from @BotFather).")
    shop = load_shop()
    offset = 0
    print(f"{shop['name']} bot is running. Press Ctrl+C to stop.")
    while True:
        try:
            updates = tg("getUpdates", offset=offset, timeout=30).get("result", [])
        except Exception as exc:  # keep the bot alive on network hiccups
            print("poll error:", exc)
            time.sleep(3)
            continue
        for update in updates:
            offset = update["update_id"] + 1
            message = update.get("message") or {}
            text = message.get("text", "")
            chat_id = (message.get("chat") or {}).get("id")
            if not text or not chat_id:
                continue
            reply = answer(text, shop)
            tg("sendMessage", chat_id=chat_id, text=reply)
            if ADMIN_ID and looks_like_order(text):
                tg("sendMessage", chat_id=ADMIN_ID,
                   text=f"🛒 New order:\n{text}")


if __name__ == "__main__":
    main()
