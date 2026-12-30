# Telegram Shop Bot

A small open-source Telegram bot for small online shops in Bangladesh.
Customers ask about price, delivery and payment in **Bangla, Roman Bangla
or English** — the bot answers instantly from your shop info and takes
Cash-on-Delivery orders, forwarding each order to the shop owner.

Built with the Python standard library only. No packages to install.

## Quick start

1. Create a bot with [@BotFather](https://t.me/BotFather) on Telegram
   (`/newbot`) and copy the token.
2. Edit `shop.json` — your shop name, products, prices, delivery charges
   and payment methods.
3. Run it:

```bash
export BOT_TOKEN="your-bot-token"
export ADMIN_ID="your-telegram-user-id"   # optional: order alerts
python3 bot.py
```

4. Open your bot in Telegram and send `dam koto` — it replies with your
   price list. Send `order` and it asks for name, phone and address.
   When a customer sends a mobile number, the order is forwarded to
   `ADMIN_ID`.

## What it understands

| Customer writes | Bot replies |
| --- | --- |
| `দাম কত` / `dam koto` / `price` | Product list with prices |
| `delivery charge koto` | Delivery charges and time |
| `bkash ache?` / `cod` | Payment methods |
| `order korte chai` | Asks for name, phone, address |
| Name + mobile number | Confirms order, alerts the owner |

## Tests

```bash
python3 -m pytest tests/
```

## License

MIT — free to use, copy and sell. See [LICENSE](LICENSE).
