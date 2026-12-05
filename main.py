# from asyncio import run
# import logging
# from aiogram import Bot, Dispatcher
# from aiogram.types import Message
# from aiogram.filters import Command
# from config import Settings

# bot = Bot(token=Settings.bot_token)
# db = Dispatcher()

# @db.message(Command("start"))
# async def start(message: Message):
#     await message.answer("Hello!")

# async def main():
#     logging.basicConfig(level=logging.INFO)
#     await db.start_polling(bot)

# if __name__ == "__main__":
#     run(main())



import hmac
import logging
from asyncio import run

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, Update
from fastapi import FastAPI, HTTPException, Request

from config import Settings


logging.basicConfig(level=logging.INFO)

bot = Bot(token=Settings.bot_token)
db = Dispatcher()
app = FastAPI()


@db.message(Command("start"))
async def start(message: Message):
    await message.answer("Hello!")


@app.get("/")
async def healthcheck():
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(request: Request):
    # Проверяем секретный заголовок Telegram
    received_secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token", ""
    )

    if not Settings.webhook_secret or not hmac.compare_digest(
        received_secret, Settings.webhook_secret
    ):
        raise HTTPException(status_code=403, detail="Forbidden")

    # Получаем обновление Telegram
    try:
        data = await request.json()
        update = Update.model_validate(
            data,
            context={"bot": bot}
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid update")

    # Передаём обновление Dispatcher
    await db.feed_update(bot, update)

    return {"ok": True}


# Локальный запуск через polling
async def main():
    await db.start_polling(bot)


if __name__ == "__main__":
    run(main())


