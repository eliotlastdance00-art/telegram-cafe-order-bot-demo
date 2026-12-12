<p align="center">
  <img src="docs/logo.svg" alt="Cafe order bot logo" width="112" />
</p>

<h1 align="center">Telegram Cafe Order Bot</h1>

<p align="center">
  <b>A Telegram ordering bot for cafes, restaurants and bakeries.</b><br/>
  Customers browse the menu, fill a cart and check out. The owner gets every order in Telegram, ready to cook.
</p>

<p align="center">
  <a href="https://github.com/eliotlastdance00-art/telegram-cafe-order-bot-demo/actions/workflows/tests.yml"><img src="https://github.com/eliotlastdance00-art/telegram-cafe-order-bot-demo/actions/workflows/tests.yml/badge.svg" alt="tests" /></a>
  <img src="https://img.shields.io/badge/python-3.10%20%7C%203.12%20%7C%203.13-3776AB?logo=python&logoColor=white" alt="Python 3.10 | 3.12 | 3.13" />
  <img src="https://img.shields.io/badge/python--telegram--bot-v22-26A5E4?logo=telegram&logoColor=white" alt="python-telegram-bot v22" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT license" /></a>
</p>

<p align="center">
  <a href="#-features">Features</a> •
  <a href="#-order-flow">Order flow</a> •
  <a href="#-quick-start">Quick start</a> •
  <a href="#-customise-it">Customise</a> •
  <a href="#-want-one-for-your-business">Hire me</a>
</p>

<p align="center">
  <img src="docs/screenshot.jpg" alt="Cafe order bot: pick items, review the cart and total, owner receives the order" width="860" />
</p>

> [!NOTE]
> **Demo project.** The cafe, menu, address and prices are placeholders, not a real client. The screenshots are taken from the running bot.

## ✨ Features

| | Feature | What it does |
|---|---|---|
| 🍽 | **Menu by category** | Drinks, bakery and hot food, each item with its price |
| 🛒 | **Live cart** | Add and remove items; the total updates on every change |
| 🚚 | **Delivery or pickup** | Delivery adds a fee automatically; pickup skips the address step |
| 📇 | **Checkout** | Collects name, phone and delivery address, then shows a summary |
| 🔔 | **Owner notification** | Items, total and contact details arrive in the owner's Telegram instantly |
| ↩️ | **Easy navigation** | Back buttons on every screen and `/cancel` at any step |
| 🛡 | **Safe input** | User text and menu names are HTML-escaped; stickers and photos get a polite "please send text" |

## 🧭 Order flow

```mermaid
flowchart LR
    A([/start]) --> B[Categories] --> C[Items] -->|add| D[🛒 Cart]
    D -->|add more| B
    D -->|checkout| E{Delivery or pickup?}
    E -->|Delivery| F[Name → Phone → Address]
    E -->|Pickup| G[Name → Phone]
    F --> H[Summary + total]
    G --> H
    H -->|Confirm| I([🎉 Order placed])
    I -. instant message .-> O[(📱 Owner's Telegram)]
```

## 🚀 Quick start

```bash
git clone https://github.com/eliotlastdance00-art/telegram-cafe-order-bot-demo.git
cd telegram-cafe-order-bot-demo
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env              # then put your values in .env
python bot.py
```

| Variable | Where to get it |
|---|---|
| `TELEGRAM_BOT_TOKEN` | [@BotFather](https://t.me/BotFather) → `/newbot` |
| `OWNER_CHAT_ID` | [@userinfobot](https://t.me/userinfobot) → your numeric ID |

## 🧪 Tests

```bash
python -m unittest discover -s tests -v
```

11 tests cover the checkout steps, navigation between screens (back to categories, view cart, back to cart) and HTML escaping. They run on every push in GitHub Actions on Python 3.10, 3.12 and 3.13.

## 🎨 Customise it

Edit `MENU_CATEGORIES` in `bot.py` to set your own items and prices; the delivery fee, contact text and FAQ live in the same file. Popular extras:

- 📊 Order log in **Google Sheets** (see the [lead bot demo](https://github.com/eliotlastdance00-art/telegram-sheets-lead-bot-demo))
- 💳 Online payments
- 🕘 Opening-hours check, so orders are only taken while the kitchen is open
- 🌍 Several languages
- ☁️ Hosting on a server so the bot runs 24/7

## 📁 Project structure

```
bot.py            menu, cart, checkout and owner notification
config.py         reads settings from environment variables
tests/            unit tests (unittest)
docs/             logo and screenshot
.env.example      template for your settings
```

## 🤖 More demos

| Demo | What it shows |
|---|---|
| [Booking & FAQ bot](https://github.com/eliotlastdance00-art/telegram-booking-bot-demo) | Step-by-step appointment booking with owner notification |
| [Lead bot + Google Sheets](https://github.com/eliotlastdance00-art/telegram-sheets-lead-bot-demo) | Lead form that saves every submission to a Google Sheet |

## 💼 Want one for your business?

I build custom Telegram bots for cafes, shops, salons and service businesses: bookings, orders, lead forms, Google Sheets, admin notifications and hosting. You get the full source code and a setup guide.

<a href="https://www.fiverr.com/s/zAzbLoe"><img src="https://img.shields.io/badge/Order%20on%20Fiverr-1DBF73?style=for-the-badge&logo=fiverr&logoColor=white" alt="Order on Fiverr" /></a>

---

<sub>Built with <a href="https://python-telegram-bot.org/">python-telegram-bot</a> v22 · MIT license · by <a href="https://github.com/eliotlastdance00-art">Osman</a></sub>
