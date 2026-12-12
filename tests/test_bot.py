import unittest
from unittest.mock import AsyncMock, MagicMock
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

class TestCafeBotConfig(unittest.TestCase):
    def test_config_import(self):
        import config
        self.assertTrue(hasattr(config, "BOT_TOKEN"))
        self.assertTrue(hasattr(config, "OWNER_CHAT_ID"))

    def test_bot_import(self):
        import bot
        self.assertTrue(hasattr(bot, "start"))
        self.assertTrue(hasattr(bot, "main"))
        self.assertTrue(hasattr(bot, "SELECTING_ACTION"))
        self.assertTrue(hasattr(bot, "BROWSING_CATEGORY"))
        self.assertTrue(hasattr(bot, "VIEWING_CART"))
        self.assertTrue(hasattr(bot, "CHECKOUT_TYPE"))
        self.assertTrue(hasattr(bot, "CHECKOUT_NAME"))
        self.assertTrue(hasattr(bot, "CHECKOUT_PHONE"))
        self.assertTrue(hasattr(bot, "CHECKOUT_ADDRESS"))
        self.assertTrue(hasattr(bot, "CHECKOUT_CONFIRM"))

    def test_bot_handlers_exist(self):
        import bot
        self.assertTrue(callable(bot.start))
        self.assertTrue(callable(bot.menu_callback))
        self.assertTrue(callable(bot.browse_category_callback))
        self.assertTrue(callable(bot.show_cart))
        self.assertTrue(callable(bot.cart_action_callback))
        self.assertTrue(callable(bot.checkout_type_callback))
        self.assertTrue(callable(bot.checkout_name))
        self.assertTrue(callable(bot.checkout_phone))
        self.assertTrue(callable(bot.checkout_address))
        self.assertTrue(callable(bot.order_confirm_callback))
        self.assertTrue(callable(bot.cancel))
        self.assertTrue(callable(bot.fallback_text))

class TestCafeBotNonTextInput(unittest.IsolatedAsyncioTestCase):
    async def test_checkout_name_non_text(self):
        import bot
        update = MagicMock()
        update.message = MagicMock()
        update.message.text = None
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        result = await bot.checkout_name(update, context)
        self.assertEqual(result, bot.CHECKOUT_NAME)
        update.message.reply_text.assert_awaited_with("Please send text")

    async def test_checkout_phone_non_text(self):
        import bot
        update = MagicMock()
        update.message = MagicMock()
        update.message.text = None
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        result = await bot.checkout_phone(update, context)
        self.assertEqual(result, bot.CHECKOUT_PHONE)
        update.message.reply_text.assert_awaited_with("Please send text")

    async def test_checkout_address_non_text(self):
        import bot
        update = MagicMock()
        update.message = MagicMock()
        update.message.text = None
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        result = await bot.checkout_address(update, context)
        self.assertEqual(result, bot.CHECKOUT_ADDRESS)
        update.message.reply_text.assert_awaited_with("Please send text")

    async def test_fallback_text_non_text(self):
        import bot
        update = MagicMock()
        update.message = MagicMock()
        update.message.text = None
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        result = await bot.fallback_text(update, context)
        self.assertEqual(result, bot.SELECTING_ACTION)
        update.message.reply_text.assert_awaited_with("Please send text")

def _query_update(data):
    update = MagicMock()
    update.message = None
    q = MagicMock()
    q.data = data
    q.answer = AsyncMock()
    q.edit_message_text = AsyncMock()
    update.callback_query = q
    return update


class TestNavigationFixes(unittest.IsolatedAsyncioTestCase):
    async def test_back_to_categories_from_category_screen(self):
        import bot
        update = _query_update("menu_browse")
        context = MagicMock(); context.user_data = {"cart": {}}
        result = await bot.browse_category_callback(update, context)
        self.assertEqual(result, bot.BROWSING_CATEGORY)
        self.assertIn("Select a category", update.callback_query.edit_message_text.await_args.args[0])

    async def test_view_cart_from_category_screen(self):
        import bot
        update = _query_update("menu_cart")
        context = MagicMock(); context.user_data = {"cart": {"item_espresso": {"name": "Espresso", "price": 3.0, "qty": 2}}}
        result = await bot.browse_category_callback(update, context)
        self.assertEqual(result, bot.VIEWING_CART)
        self.assertIn("$6.00", update.callback_query.edit_message_text.await_args.args[0])

    async def test_back_to_cart_from_checkout_type(self):
        import bot
        update = _query_update("menu_cart")
        context = MagicMock(); context.user_data = {"cart": {"item_latte": {"name": "Caffè Latte", "price": 5.0, "qty": 1}}}
        result = await bot.checkout_type_callback(update, context)
        self.assertEqual(result, bot.VIEWING_CART)

    async def test_category_name_ampersand_is_escaped(self):
        import bot
        update = _query_update("cat_coffee")
        context = MagicMock(); context.user_data = {"cart": {}}
        await bot.browse_category_callback(update, context)
        text = update.callback_query.edit_message_text.await_args.args[0]
        self.assertIn("Coffee &amp; Drinks", text)


if __name__ == "__main__":
    unittest.main()
