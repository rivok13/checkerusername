import asyncio
try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

import logging
from pyrogram import Client
from pyrogram.errors import FloodWait

# --- НАСТРОЙКИ USERBOT И БОТА (ОБЩИЕ API КЛЮЧИ) ---
API_ID = 39070627
API_HASH = 'f3a12c7e32b1b64555f2c87862e8921f' 

# --- НАСТРОЙКИ БОТА ДЛЯ УВЕДОМЛЕНИЙ ---
BOT_TOKEN = '8349570938:AAHDqLzeUUmI5io7DikIbfyz6NgFj1vNVmI'
MY_USER_ID = 7299633011 # СЮДА_ВСТАВЬТЕ_ВАШ_ЧИСЛОВОЙ_ID

# Список целей (можно юзернеймы или ID)
TARGETS = ["@bogvilimanov", "@usedcloud"] 

CHECK_INTERVAL = 35  # 3 минуты

logging.basicConfig(level=logging.INFO)

# Инициализируем клиента userbot'а (он мониторит)
app = Client("my_account", api_id=API_ID, api_hash=API_HASH)

# Инициализируем клиента бота, используя ТОТ ЖЕ API_ID и API_HASH
bot_app = Client(
    "my_bot_session", 
    api_id=API_ID, 
    api_hash=API_HASH, 
    bot_token=BOT_TOKEN
)

# Словарь для хранения последних известных юзернеймов
cache = {}

async def monitor():
    # Запускаем сразу оба клиента
    async with app, bot_app:
        logging.info("Мониторинг запущен от имени вашего аккаунта...")
        
        while True:
            for target in TARGETS:
                try:
                    chat = await app.get_chat(target)
                    current_username = chat.username
                    
                    if target not in cache:
                        cache[target] = current_username
                        logging.info(f"Запомнил {target}: @{current_username}")
                    else:
                        if current_username != cache[target]:
                            msg = (f"ИЗМЕНЕНИЕ\n"
                                   f"Объект слежки: {target}\n"
                                   f"Старый юзернейм: @{cache[target]}\n"
                                   f"Новый юзернейм: @{current_username}")
                            
                            # Отправляем сообщение через бота вам в личку
                            await bot_app.send_message(MY_USER_ID, msg)
                            cache[target] = current_username
                            logging.info(f"Обнаружена смена для {target}")

                except FloodWait as e:
                    await asyncio.sleep(e.value)
                except Exception as e:
                    logging.error(f"Ошибка при проверке {target}: {e}")

                await asyncio.sleep(2)

            await asyncio.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    app.run(monitor())
