# salex/bot/app.py
"""
Aiogram 3.7 application entrypoint.
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from salex.core.config import settings
from salex.core.logging import configure_logging

# Import handlers
from salex.bot.handlers import start, menu, products
from salex.bot.handlers.accounts import router as accounts_router
from salex.bot.handlers.my_products import router as my_products_router
from salex.bot.handlers.packages import router as packages_router
from salex.bot.handlers.settings import router as settings_router
from salex.bot.middlewares import DatabaseMiddleware

# Setup logging
configure_logging()
logger = logging.getLogger(__name__)


def setup_handlers(dp: Dispatcher) -> None:
    """
    Register all bot handlers.

    :param dp: Dispatcher instance.
    """
    # Register routers
    dp.include_router(start.router)
    dp.include_router(menu.router)
    dp.include_router(accounts_router)
    dp.include_router(products.router)
    dp.include_router(my_products_router)
    dp.include_router(packages_router)
    dp.include_router(settings_router)

    logger.info("Handlers registered")


async def on_startup(bot: Bot) -> None:
    """
    Startup hook.

    :param bot: Bot instance.
    """
    logger.info("Bot starting up...")
    # Set bot commands if needed
    # await bot.set_my_commands([...])


async def on_shutdown(bot: Bot) -> None:
    """
    Shutdown hook.

    :param bot: Bot instance.
    """
    logger.info("Bot shutting down...")


async def main() -> None:
    """
    Main entrypoint for the Telegram bot.
    """
    # Initialize bot and dispatcher
    bot = Bot(token=settings.BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Setup database session middleware
    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(DatabaseMiddleware())

    # Setup handlers
    setup_handlers(dp)

    # Setup startup/shutdown hooks
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    logger.info("Starting bot polling...")
    try:
        # Start polling
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

