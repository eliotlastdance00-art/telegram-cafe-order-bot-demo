import html
import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)
from config import BOT_TOKEN, OWNER_CHAT_ID

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Conversation states
(
    SELECTING_ACTION,
    BROWSING_CATEGORY,
    VIEWING_CART,
    CHECKOUT_TYPE,
    CHECKOUT_NAME,
    CHECKOUT_PHONE,
    CHECKOUT_ADDRESS,
    CHECKOUT_CONFIRM,
) = range(8)

# Menu data definition
MENU_CATEGORIES = {
    "cat_coffee": {
        "name": "☕ Coffee & Drinks",
        "items": {
            "item_espresso": {"name": "Espresso", "price": 3.00},
            "item_cappuccino": {"name": "Cappuccino", "price": 4.50},
            "item_latte": {"name": "Caffè Latte", "price": 5.00},
            "item_iced_tea": {"name": "Iced Peach Tea", "price": 3.50},
        },
    },
    "cat_bakery": {
        "name": "🥐 Bakery & Pastries",
        "items": {
            "item_croissant": {"name": "Butter Croissant", "price": 3.50},
            "item_muffin": {"name": "Blueberry Muffin", "price": 3.00},
            "item_cake": {"name": "Chocolate Slice Cake", "price": 5.50},
        },
    },
    "cat_food": {
        "name": "🥪 Hot Food & Snacks",
        "items": {
            "item_avocado": {"name": "Avocado Toast", "price": 7.50},
            "item_sandwich": {"name": "Chicken Club Sandwich", "price": 9.00},
            "item_pizza": {"name": "Margherita Pizza Slice", "price": 6.00},
        },
    },
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Send welcome message and main menu on /start."""
    user = update.effective_user
    logger.info("User %s started the cafe bot.", user.first_name)

    if "cart" not in context.user_data:
        context.user_data["cart"] = {}

    keyboard = [
        [InlineKeyboardButton("📋 Browse Menu", callback_data="menu_browse")],
        [InlineKeyboardButton("🛒 View Cart / Checkout", callback_data="menu_cart")],
        [InlineKeyboardButton("📞 Contact & Hours", callback_data="menu_contact")],
        [InlineKeyboardButton("❓ FAQs", callback_data="menu_faq")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    welcome_text = (
        f"Hello <b>{html.escape(user.first_name or 'there')}</b>! Welcome to <b>BotForge Artisan Cafe</b> ☕\n\n"
        "I am your automated ordering assistant. Please choose an option below:"
    )

    if update.message:
        await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode="HTML")
    elif update.callback_query:
        query = update.callback_query
        await query.answer()
        await query.edit_message_text(welcome_text, reply_markup=reply_markup, parse_mode="HTML")

    return SELECTING_ACTION


async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle main menu button selections."""
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "menu_browse":
        keyboard = []
        for cat_id, cat_info in MENU_CATEGORIES.items():
            keyboard.append([InlineKeyboardButton(cat_info["name"], callback_data=cat_id)])
        keyboard.append([InlineKeyboardButton("« Back to Main Menu", callback_data="menu_main")])

        await query.edit_message_text(
            "<b>Select a category:</b>",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML",
        )
        return BROWSING_CATEGORY

    elif data == "menu_cart":
        return await show_cart(update, context)

    elif data == "menu_contact":
        keyboard = [[InlineKeyboardButton("« Back to Main Menu", callback_data="menu_main")]]
        contact_text = (
            "📞 <b>Contact &amp; Location</b>\n\n"
            "• Address: 456 Espresso Avenue, Brewtown\n"
            "• Phone: +1 (555) 382-9100\n"
            "• Hours: Daily 7:00 AM - 9:00 PM"
        )
        await query.edit_message_text(
            contact_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML"
        )
        return SELECTING_ACTION

    elif data == "menu_faq":
        keyboard = [[InlineKeyboardButton("« Back to Main Menu", callback_data="menu_main")]]
        faq_text = (
            "❓ <b>Frequently Asked Questions</b>\n\n"
            "• <b>Delivery time?</b> Usually 30-45 minutes.\n"
            "• <b>Payment?</b> Pay upon delivery or pickup (Cash/Card).\n"
            "• <b>Dietary options?</b> Oat milk and gluten-free pastries available upon request."
        )
        await query.edit_message_text(
            faq_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML"
        )
        return SELECTING_ACTION

    elif data == "menu_main":
        return await start(update, context)

    return SELECTING_ACTION


async def browse_category_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle category selection and item browsing."""
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("menu_"):
        return await menu_callback(update, context)

    if data in MENU_CATEGORIES:
        context.user_data["current_category"] = data
        cat = MENU_CATEGORIES[data]
        keyboard = []
        for item_id, item_info in cat["items"].items():
            btn_text = f"{item_info['name']} (${item_info['price']:.2f})"
            keyboard.append([InlineKeyboardButton(btn_text, callback_data=item_id)])
        keyboard.append([InlineKeyboardButton("« Back to Categories", callback_data="menu_browse")])

        await query.edit_message_text(
            f"<b>{html.escape(cat['name'])}</b>\n\nClick an item to add it to your cart:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML",
        )
        return BROWSING_CATEGORY

    # Check if an item was clicked
    current_cat_id = context.user_data.get("current_category", "cat_coffee")
    cat = MENU_CATEGORIES.get(current_cat_id, MENU_CATEGORIES["cat_coffee"])

    if data in cat["items"]:
        item = cat["items"][data]
        item_name = item["name"]
        price = item["price"]

        if "cart" not in context.user_data:
            context.user_data["cart"] = {}

        cart = context.user_data["cart"]
        if data in cart:
            cart[data]["qty"] += 1
        else:
            cart[data] = {"name": item_name, "price": price, "qty": 1}

        # Redisplay category with confirmation message
        keyboard = []
        for i_id, i_info in cat["items"].items():
            btn_text = f"{i_info['name']} (${i_info['price']:.2f})"
            keyboard.append([InlineKeyboardButton(btn_text, callback_data=i_id)])
        keyboard.append([InlineKeyboardButton("🛒 View Cart / Checkout", callback_data="menu_cart")])
        keyboard.append([InlineKeyboardButton("« Back to Categories", callback_data="menu_browse")])

        await query.edit_message_text(
            f"✅ Added <b>{html.escape(item_name)}</b> to cart!\n\n"
            f"<b>{html.escape(cat['name'])}</b>\n\nClick another item or view your cart:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML",
        )
        return BROWSING_CATEGORY

    return BROWSING_CATEGORY


async def show_cart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Display current cart items and total."""
    query = update.callback_query
    await query.answer()

    cart = context.user_data.get("cart", {})
    if not cart:
        keyboard = [
            [InlineKeyboardButton("📋 Browse Menu", callback_data="menu_browse")],
            [InlineKeyboardButton("« Main Menu", callback_data="menu_main")],
        ]
        await query.edit_message_text(
            "🛒 Your cart is currently empty.",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML",
        )
        return SELECTING_ACTION

    cart_text = "🛒 <b>Your Order Cart</b>\n\n"
    total = 0.0
    keyboard = []

    for item_id, info in cart.items():
        subtotal = info["price"] * info["qty"]
        total += subtotal
        cart_text += f"• {html.escape(info['name'])} x{info['qty']} - ${subtotal:.2f}\n"
        keyboard.append([
            InlineKeyboardButton(f"❌ Remove {info['name']}", callback_data=f"remove_{item_id}")
        ])

    cart_text += f"\n<b>Total: ${total:.2f}</b>"

    keyboard.append([InlineKeyboardButton("🛍️ Proceed to Checkout", callback_data="checkout_start")])
    keyboard.append([InlineKeyboardButton("➕ Add More Items", callback_data="menu_browse")])
    keyboard.append([InlineKeyboardButton("« Main Menu", callback_data="menu_main")])

    await query.edit_message_text(
        cart_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="HTML"
    )
    return VIEWING_CART


async def cart_action_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle cart management actions (remove item or start checkout)."""
    query = update.callback_query
    await query.answer()
    data = query.data

    if data.startswith("remove_"):
        item_id = data[len("remove_"):]
        cart = context.user_data.get("cart", {})
        if item_id in cart:
            cart[item_id]["qty"] -= 1
            if cart[item_id]["qty"] <= 0:
                del cart[item_id]
        return await show_cart(update, context)

    elif data == "checkout_start":
        keyboard = [
            [InlineKeyboardButton("🛵 Delivery (+$3.00)", callback_data="type_delivery")],
            [InlineKeyboardButton("🛍️ Pickup (Free)", callback_data="type_pickup")],
            [InlineKeyboardButton("« Back to Cart", callback_data="menu_cart")],
        ]
        await query.edit_message_text(
            "<b>Choose fulfillment method:</b>",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML",
        )
        return CHECKOUT_TYPE

    elif data == "menu_browse":
        keyboard = []
        for cat_id, cat_info in MENU_CATEGORIES.items():
            keyboard.append([InlineKeyboardButton(cat_info["name"], callback_data=cat_id)])
        keyboard.append([InlineKeyboardButton("« Back to Main Menu", callback_data="menu_main")])

        await query.edit_message_text(
            "<b>Select a category:</b>",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="HTML",
        )
        return BROWSING_CATEGORY

    elif data == "menu_main":
        return await start(update, context)

    return VIEWING_CART


async def checkout_type_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle delivery vs pickup choice."""
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "type_delivery":
        context.user_data["fulfillment"] = "Delivery"
    elif data == "type_pickup":
        context.user_data["fulfillment"] = "Pickup"
    else:
        return await show_cart(update, context)

    await query.edit_message_text(
        "Please enter your <b>Full Name</b>:",
        parse_mode="HTML",
    )
    return CHECKOUT_NAME


async def checkout_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Capture customer name."""
    if not update.message or not update.message.text:
        message = update.message or update.effective_message
        if message:
            await message.reply_text("Please send text")
        return CHECKOUT_NAME

    name_text = update.message.text.strip()
    if not name_text or len(name_text) < 2:
        await update.message.reply_text("Please enter a valid full name:")
        return CHECKOUT_NAME

    context.user_data["customer_name"] = html.escape(name_text)

    await update.message.reply_text(
        "Please enter your <b>Phone Number</b> (e.g., +15551234567):",
        parse_mode="HTML",
    )
    return CHECKOUT_PHONE


async def checkout_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Capture customer phone number."""
    if not update.message or not update.message.text:
        message = update.message or update.effective_message
        if message:
            await message.reply_text("Please send text")
        return CHECKOUT_PHONE

    phone_text = update.message.text.strip()
    if not phone_text or len(phone_text) < 6:
        await update.message.reply_text("Please enter a valid phone number:")
        return CHECKOUT_PHONE

    context.user_data["customer_phone"] = html.escape(phone_text)

    fulfillment = context.user_data.get("fulfillment")
    if fulfillment == "Delivery":
        await update.message.reply_text(
            "Please enter your <b>Delivery Address</b>:",
            parse_mode="HTML",
        )
        return CHECKOUT_ADDRESS
    else:
        # Skip address for pickup, go straight to confirmation summary
        return await show_order_summary(update, context)


async def checkout_address(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Capture delivery address."""
    if not update.message or not update.message.text:
        message = update.message or update.effective_message
        if message:
            await message.reply_text("Please send text")
        return CHECKOUT_ADDRESS

    address_text = update.message.text.strip()
    if not address_text or len(address_text) < 5:
        await update.message.reply_text("Please enter a valid delivery address:")
        return CHECKOUT_ADDRESS

    context.user_data["customer_address"] = html.escape(address_text)
    return await show_order_summary(update, context)


async def show_order_summary(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Display final order summary for confirmation."""
    cart = context.user_data.get("cart", {})
    fulfillment = context.user_data.get("fulfillment", "Pickup")
    name = context.user_data.get("customer_name")
    phone = context.user_data.get("customer_phone")
    address = context.user_data.get("customer_address", "N/A (Pickup)")

    subtotal = sum(info["price"] * info["qty"] for info in cart.values())
    delivery_fee = 3.00 if fulfillment == "Delivery" else 0.00
    total = subtotal + delivery_fee

    summary = "📋 <b>Order Summary</b>\n\n"
    for info in cart.values():
        summary += f"• {html.escape(info['name'])} x{info['qty']} - ${(info['price'] * info['qty']):.2f}\n"

    summary += f"\nSubtotal: ${subtotal:.2f}"
    if fulfillment == "Delivery":
        summary += f"\nDelivery Fee: ${delivery_fee:.2f}"
    summary += f"\n<b>Total: ${total:.2f}</b>\n\n"

    summary += f"• <b>Fulfillment:</b> {fulfillment}\n"
    summary += f"• <b>Name:</b> {name}\n"
    summary += f"• <b>Phone:</b> {phone}\n"
    if fulfillment == "Delivery":
        summary += f"• <b>Address:</b> {address}\n"

    summary += "\nPlease confirm your order:"

    keyboard = [
        [InlineKeyboardButton("✅ Confirm & Place Order", callback_data="order_confirm")],
        [InlineKeyboardButton("❌ Cancel Order", callback_data="order_cancel")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    message = update.message or update.effective_message
    if message:
        await message.reply_text(summary, reply_markup=reply_markup, parse_mode="HTML")

    return CHECKOUT_CONFIRM


async def order_confirm_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Finalize order, notify owner, and confirm to user."""
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "order_cancel":
        await query.edit_message_text("Order cancelled. Send /start whenever you're ready.")
        context.user_data.clear()
        return ConversationHandler.END

    cart = context.user_data.get("cart", {})
    fulfillment = context.user_data.get("fulfillment", "Pickup")
    name = context.user_data.get("customer_name")
    phone = context.user_data.get("customer_phone")
    address = context.user_data.get("customer_address", "N/A")
    user = update.effective_user

    subtotal = sum(info["price"] * info["qty"] for info in cart.values())
    delivery_fee = 3.00 if fulfillment == "Delivery" else 0.00
    total = subtotal + delivery_fee

    # Confirm to user
    await query.edit_message_text(
        "🎉 <b>Order Placed Successfully!</b>\n\n"
        "Thank you for ordering with BotForge Artisan Cafe! Your order has been sent to our kitchen. We'll be in touch shortly.\n\n"
        "Send /start to place another order.",
        parse_mode="HTML",
    )

    # Notify owner if OWNER_CHAT_ID is set
    if OWNER_CHAT_ID:
        try:
            items_str = "\n".join([f"• {html.escape(info['name'])} x{info['qty']} (${info['price'] * info['qty']:.2f})" for info in cart.values()])
            owner_message = (
                "🔔 <b>New Cafe Order!</b>\n\n"
                f"• <b>Customer:</b> {name} (@{html.escape(user.username or 'N/A')}, ID: {user.id})\n"
                f"• <b>Phone:</b> {phone}\n"
                f"• <b>Fulfillment:</b> {fulfillment}\n"
            )
            if fulfillment == "Delivery":
                owner_message += f"• <b>Address:</b> {address}\n"
            owner_message += f"\n<b>Items:</b>\n{items_str}\n\n"
            owner_message += f"<b>Total:</b> ${total:.2f}"

            await context.bot.send_message(
                chat_id=OWNER_CHAT_ID, text=owner_message, parse_mode="HTML"
            )
            logger.info("Forwarded order notification to owner chat ID %s", OWNER_CHAT_ID)
        except Exception as e:
            logger.error("Failed to notify owner: %s", e)

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancel conversation."""
    message = update.message or update.effective_message
    if message:
        await message.reply_text("Order cancelled. Send /start to restart.")
    context.user_data.clear()
    return ConversationHandler.END


async def fallback_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Handle unexpected text outside flows."""
    if not update.message or not update.message.text:
        message = update.message or update.effective_message
        if message:
            await message.reply_text("Please send text")
        return SELECTING_ACTION
    await update.message.reply_text("Please use the menu buttons or send /start to open the main menu.")
    return SELECTING_ACTION


def main() -> None:
    """Run the bot."""
    if not BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN environment variable is not set!")
        print("Error: TELEGRAM_BOT_TOKEN environment variable is not set.")
        return

    application = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            SELECTING_ACTION: [
                CallbackQueryHandler(menu_callback, pattern="^menu_"),
                CommandHandler("start", start),
            ],
            BROWSING_CATEGORY: [
                CallbackQueryHandler(browse_category_callback, pattern="^(cat_|item_|menu_)"),
            ],
            VIEWING_CART: [
                CallbackQueryHandler(cart_action_callback, pattern="^(remove_|checkout_|menu_)"),
            ],
            CHECKOUT_TYPE: [
                CallbackQueryHandler(checkout_type_callback, pattern="^(type_|menu_)"),
            ],
            CHECKOUT_NAME: [
                MessageHandler(~filters.COMMAND, checkout_name),
                CommandHandler("cancel", cancel),
            ],
            CHECKOUT_PHONE: [
                MessageHandler(~filters.COMMAND, checkout_phone),
                CommandHandler("cancel", cancel),
            ],
            CHECKOUT_ADDRESS: [
                MessageHandler(~filters.COMMAND, checkout_address),
                CommandHandler("cancel", cancel),
            ],
            CHECKOUT_CONFIRM: [
                CallbackQueryHandler(order_confirm_callback, pattern="^order_"),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel), CommandHandler("start", start)],
    )

    application.add_handler(conv_handler)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, fallback_text))

    logger.info("Starting Cafe Order Bot...")
    application.run_polling()


if __name__ == "__main__":
    main()
