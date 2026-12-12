# Telegram Cafe Order Bot (Demo)

> **Demo project** by BotForge Studio. The cafe, menu, address and prices are placeholders, not a real client.

A Telegram ordering bot for cafes, restaurants and bakeries: customers browse the menu, build a cart, choose delivery or pickup, leave their contact details, and the owner gets every confirmed order instantly in Telegram.

![Cafe order bot: pick items, cart and total, owner gets the order](docs/screenshot.jpg)

## Features

- Menu by category (drinks, bakery, hot food) with prices
- Cart: add items, remove items, live total
- Delivery (with fee) or pickup
- Collects name, phone and delivery address
- Order summary and confirmation
- Instant owner notification with items, total and contact details
- Safe input handling: user text is HTML-escaped; stickers/photos get a polite "Please send text"
- `/cancel` at any step; token and owner ID come from environment variables

## Quick start

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then put your values in .env
python bot.py
```

| Variable | Where to get it |
|---|---|
| `TELEGRAM_BOT_TOKEN` | [@BotFather](https://t.me/BotFather) → `/newbot` |
| `OWNER_CHAT_ID` | [@userinfobot](https://t.me/userinfobot) |

## Tests

```bash
python -m unittest discover -s tests -v
```

## Customising

Edit `MENU_CATEGORIES` in `bot.py` to set your own items and prices; change the delivery fee, contact text and FAQ in the same file. Common extras: Google Sheets order log, payments, multiple languages, opening-hours checks.

## More demos

- [Telegram booking & FAQ bot](https://github.com/eliotlastdance00-art/telegram-booking-bot-demo)
- [Telegram lead bot with Google Sheets](https://github.com/eliotlastdance00-art/telegram-sheets-lead-bot-demo)

Built with [python-telegram-bot](https://python-telegram-bot.org/) v22. MIT license.

## Want a bot like this for your business?

I build custom Telegram bots for cafes, salons, shops and service businesses: bookings, orders, lead forms, Google Sheets, admin notifications and 24/7 hosting.

<a href="https://www.fiverr.com/s/zAzbLoe"><img src="https://img.shields.io/badge/Order%20on%20Fiverr-1DBF73?style=for-the-badge&logo=fiverr&logoColor=white" alt="Order on Fiverr" /></a>
