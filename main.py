import logging
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest

# --- AYARLAR ---
API_TOKEN = '8402284125:AAFa8NCd7WJcydOpZZrtQIpObfRmcczkVdM'
ADMIN_ID = 1748533804
CHANNEL_ID = "@eminvbb"  # Kanal ID'si veya username
ADMIN_USERNAME = "@Eminvb"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# --- VERİ TABANI (Bellekte) ---
db = {
    "users": {}, # user_id: {data}
    "active_chats": {},
    "waiting": {"tm": {"Gyz": [], "Oglan": []}, "ru": {"Gyz": [], "Oglan": []}}
}

# --- TEXTLER (Dil Desteği) ---
TEXTS = {
    "tm": {
        "start": "Salam! Botumyza hoş geldiňiz. Dili saýlaň / Добро пожаловать! Выберите язык:",
        "force_sub": "Dowam etmek üçin ilki bilen kanalymyza agza boluň: t.me/eminvbb\nAgza bolanyňyzdan soň /start basyň.",
        "choose_gender": "Jynsyňyzy saýlaň:",
        "boy": "Oglan 👨", "girl": "Gyz 👩",
        "enter_age": "Ýaşyňyzy ýazyň (15-60 aralygy):",
        "invalid_age": "Ýalňyşlyk! Ýaşyňyzy san bilen (15 we 60 arasy) dogry ýazyň:",
        "enter_name": "Ismiňizi ýazyň:",
        "ask_phone": "Telefon belgiňizi paýlaşmak isleýärsiňizmi? (Bu hökmany däl)",
        "share_phone": "Hawa, paýlaş 📱", "skip": "Gerek däl ❌",
        "main_menu": "Esasy menýu",
        "find_partner": "Taze adam tap 🔍", "my_profile": "Profilim 👤",
        "search": "Gözlenilýär...", "partner_found": "Garşydaş tapyldy! Söhbede başlap bilersiňiz.",
        "stop_chat": "Söhbedi duruz 🛑", "chat_stopped": "Söhbet tamamlandy.",
        "admin_contact": f"Admin bilen habarlaşmak üçin: {ADMIN_USERNAME}"
    },
    "ru": {
        "start": "Привет! Добро пожаловать. Выберите язык:",
        "force_sub": "Чтобы продолжить, подпишитесь на наш канал: t.me/eminvbb\nПосле подписки нажмите /start.",
        "choose_gender": "Выберите ваш пол:",
        "boy": "Парень 👨", "girl": "Девушка 👩",
        "enter_age": "Введите ваш возраст (от 15 до 60):",
        "invalid_age": "Ошибка! Введите корректный возраст цифрами (15-60):",
        "enter_name": "Введите ваше имя:",
        "ask_phone": "Хотите поделиться номером телефона? (Необязательно)",
        "share_phone": "Да, поделиться 📱", "skip": "Пропустить ❌",
        "main_menu": "Главное меню",
        "find_partner": "Найти собеседника 🔍", "my_profile": "Мой профиль 👤",
        "search": "Поиск...", "partner_found": "Партнер найден! Можете начинать общение.",
        "stop_chat": "Остановить чат 🛑", "chat_stopped": "Чат завершен.",
        "admin_contact": f"Для связи с админом: {ADMIN_USERNAME}"
    }
}

# --- STATE'LER ---
class Reg(StatesGroup):
    lang = State()
    gender = State()
    age = State()
    name = State()
    phone = State()

class Chat(StatesGroup):
    searching = State()
    active = State()

# --- YARDIMCI FONKSİYONLAR ---
async def check_sub(user_id):
    try:
        member = await bot.get_chat_member(CHANNEL_ID, user_id)
        return member.status in ["creator", "administrator", "member"]
    except: return False

def get_lang_kb():
    return ReplyKeyboardBuilder().button(text="TM 🇹🇲").button(text="RU 🇷🇺").as_markup(resize_keyboard=True)

def main_kb(lang):
    kb = ReplyKeyboardBuilder()
    kb.button(text=TEXTS[lang]["find_partner"])
    kb.button(text=TEXTS[lang]["my_profile"])
    kb.button(text="Dili üýtget 🌐")
    kb.adjust(2)
    return kb.as_markup(resize_keyboard=True)

# --- BOT MANTIĞI ---
@dp.message(Command("start"))
async def start(message: types.Message, state: FSMContext):
    if not await check_sub(message.from_user.id):
        return await message.answer(TEXTS["tm"]["force_sub"])
    
    await message.answer(TEXTS["tm"]["start"], reply_markup=get_lang_kb())
    await state.set_state(Reg.lang)

@dp.message(Reg.lang)
async def set_lang(message: types.Message, state: FSMContext):
    lang = "tm" if "TM" in message.text else "ru"
    await state.update_data(lang=lang)
    kb = ReplyKeyboardBuilder().button(text=TEXTS[lang]["boy"]).button(text=TEXTS[lang]["girl"]).as_markup(resize_keyboard=True)
    await message.answer(TEXTS[lang]["choose_gender"], reply_markup=kb)
    await state.set_state(Reg.gender)

@dp.message(Reg.gender)
async def set_gender(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = data['lang']
    gender = "Oglan" if message.text in [TEXTS["tm"]["boy"], TEXTS["ru"]["boy"]] else "Gyz"
    await state.update_data(gender=gender)
    await message.answer(TEXTS[lang]["enter_age"], reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(Reg.age)

@dp.message(Reg.age)
async def set_age(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = data['lang']
    if not message.text.isdigit() or not (15 <= int(message.text) <= 60):
        return await message.answer(TEXTS[lang]["invalid_age"])
    await state.update_data(age=message.text)
    await message.answer(TEXTS[lang]["enter_name"])
    await state.set_state(Reg.name)

@dp.message(Reg.name)
async def set_name(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = data['lang']
    await state.update_data(name=message.text)
    
    kb = ReplyKeyboardBuilder()
    kb.button(text=TEXTS[lang]["share_phone"], request_contact=True)
    kb.button(text=TEXTS[lang]["skip"])
    await message.answer(TEXTS[lang]["ask_phone"], reply_markup=kb.as_markup(resize_keyboard=True))
    await state.set_state(Reg.phone)

@dp.message(Reg.phone)
async def set_phone(message: types.Message, state: FSMContext):
    data = await state.get_data()
    lang = data['lang']
    phone = message.contact.phone_number if message.contact else "Gizlin"
    
    db["users"][message.from_user.id] = {
        "lang": lang, "gender": data['gender'], "age": data['age'], 
        "name": data['name'], "phone": phone, "username": message.from_user.username
    }
    
    await message.answer("Hasaba alyş tamamlandy! ✅", reply_markup=main_kb(lang))
    await state.clear()

# --- ADMIN PANEL ---
@dp.message(Command("admin"))
async def admin_panel(message: types.Message):
    if message.from_user.id != ADMIN_ID: return
    
    users = db["users"]
    boys = sum(1 for u in users.values() if u['gender'] == "Oglan")
    girls = sum(1 for u in users.values() if u['gender'] == "Gyz")
    
    text = f"📊 **Admin Panel**\n\nJemi ulanyjy: {len(users)}\nErkek: {boys}\nGyz: {girls}\n\n**Ulanyjylar:**\n"
    for uid, u in users.items():
        text += f"- {u['name']} (@{u['username'] or 'Yok'}), Yaş: {u['age']}, Tel: {u['phone']}\n"
    
    await message.answer(text[:4000]) # Mesaj limiti kontrolü

# --- SOHBET MANTIĞI ---
@dp.message(F.text.in_(["Taze adam tap 🔍", "Найти собеседника 🔍"]))
async def find(message: types.Message, state: FSMContext):
    uid = message.from_user.id
    user = db["users"].get(uid)
    if not user: return await start(message, state)
    
    lang = user['lang']
    target = "Gyz" if user['gender'] == "Oglan" else "Oglan"
    
    if db["waiting"][lang][target]:
        partner_id = db["waiting"][lang][target].pop(0)
        db["active_chats"][uid] = partner_id
        db["active_chats"][partner_id] = uid
        
        await state.set_state(Chat.active)
        await dp.fsm.get_context(bot, partner_id, partner_id).set_state(Chat.active)
        
        stop_kb = ReplyKeyboardBuilder().button(text=TEXTS[lang]["stop_chat"]).as_markup(resize_keyboard=True)
        p_lang = db["users"][partner_id]['lang']
        p_stop_kb = ReplyKeyboardBuilder().button(text=TEXTS[p_lang]["stop_chat"]).as_markup(resize_keyboard=True)
        
        await message.answer(TEXTS[lang]["partner_found"], reply_markup=stop_kb)
        await bot.send_message(partner_id, TEXTS[p_lang]["partner_found"], reply_markup=p_stop_kb)
    else:
        db["waiting"][lang][user['gender']].append(uid)
        await message.answer(TEXTS[lang]["search"], reply_markup=ReplyKeyboardBuilder().button(text="Yza 🔙").as_markup(resize_keyboard=True))

@dp.message(Chat.active)
async def chatting(message: types.Message, state: FSMContext):
    uid = message.from_user.id
    partner_id = db["active_chats"].get(uid)
    user = db["users"][uid]
    lang = user['lang']

    if message.text in [TEXTS["tm"]["stop_chat"], TEXTS["ru"]["stop_chat"]]:
        if partner_id:
            p_lang = db["users"][partner_id]['lang']
            await bot.send_message(partner_id, TEXTS[p_lang]["chat_stopped"], reply_markup=main_kb(p_lang))
            await dp.fsm.get_context(bot, partner_id, partner_id).clear()
            del db["active_chats"][partner_id]
        await message.answer(TEXTS[lang]["chat_stopped"], reply_markup=main_kb(lang))
        await state.clear()
        if uid in db["active_chats"]: del db["active_chats"][uid]
        return

    if partner_id:
        try:
            if message.text: await bot.send_message(partner_id, message.text)
            elif message.photo: await bot.send_photo(partner_id, message.photo[-1].file_id, caption=message.caption)
            elif message.voice: await bot.send_voice(partner_id, message.voice.file_id)
        except:
            pass

@dp.message(F.text == "Profilim 👤" or F.text == "Мой профиль 👤")
async def profile(message: types.Message):
    u = db["users"].get(message.from_user.id)
    if u:
        await message.answer(f"👤 **Profilim**\n\nIsim: {u['name']}\nÝaş: {u['age']}\nJyns: {u['gender']}\nTel: {u['phone']}\n\n{TEXTS[u['lang']]['admin_contact']}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
