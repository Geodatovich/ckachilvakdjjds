import os
import json
import time
import glob
import requests
from telebot import TeleBot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp

# ---------- КОНФИГ ----------
BOT_TOKEN = ""  # Замени на свой
ADMIN_ID = 5034193635
DOWNLOAD_DIR = "downloads"
DATA_FILE = "data.json"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

bot = TeleBot(BOT_TOKEN)

# ---------- ДАННЫЕ ----------
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'users': {}, 'settings': {}}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

all_data = load_data()
if 'users' not in all_data:
    all_data['users'] = {}
if 'settings' not in all_data:
    all_data['settings'] = {}

DEFAULT_SETTINGS = {
    'channel_id': -1002633692730,
    'channel_link': 'https://t.me/FragmentovNet',
    'channel_check_enabled': True
}
for key, val in DEFAULT_SETTINGS.items():
    if key not in all_data['settings']:
        all_data['settings'][key] = val
save_data(all_data)

def get_user_data(chat_id):
    uid = str(chat_id)
    if uid not in all_data['users']:
        all_data['users'][uid] = {'lang': 'ru', 'count': 0, 'last_use': 0}
        save_data(all_data)
    return all_data['users'][uid]

def save_user_data(chat_id, data):
    all_data['users'][str(chat_id)] = data
    save_data(all_data)

def get_setting(key):
    return all_data['settings'].get(key)

def set_setting(key, value):
    all_data['settings'][key] = value
    save_data(all_data)

def is_admin(chat_id):
    return str(chat_id) == str(ADMIN_ID)

# ---------- ЯЗЫКИ ----------
LANGUAGES = {
    'ru': {
        'start': "🎬 Привет! Я скачиваю видео без водяных знаков.\nОтправь ссылку на TikTok, YouTube, Instagram, VK или Likee.",
        'help': "📌 Отправь ссылку на видео – скачаю в лучшем качестве.\nСмена языка – кнопка 🌐 Язык.",
        'not_link': "❌ Отправь ссылку на видео.",
        'unsupported': "❌ Поддерживаются: TikTok, YouTube, Instagram, VK, Likee.",
        'loading': "⏳ Загружаю видео...",
        'done': "✅ Готово!",
        'error': "❌ Ошибка: {}",
        'lang_changed': "🌐 Язык изменён",
        'lang_prompt': "Выбери язык:",
        'menu_lang': "🌐 Язык",
        'menu_help': "❓ Помощь",
        'admin_panel': "👑 Админ-панель",
        'stats': "📊 Статистика",
        'broadcast': "📨 Рассылка",
        'stats_text': "📊 Статистика:\n👥 Пользователей: {users}\n📥 Скачиваний: {downloads}\n\n🏆 Топ-5:\n{top}",
        'broadcast_prompt': "Введите текст для рассылки (или /cancel):",
        'broadcast_sent': "✅ Рассылка отправлена {count} пользователям.",
        'broadcast_cancel': "❌ Отменено.",
        'sub_required': "❌ Подпишись на канал:",
        'sub_button': "📢 Подписаться",
        'check_sub': "✅ Проверить",
        'sub_success': "✅ Подписка подтверждена!",
        'sub_fail': "❌ Не подписан.",
        'channel_settings': "📢 Настройки канала",
        'channel_current': "ID: `{id}`\nСсылка: {link}\nПроверка: {status}",
        'channel_change_id': "✏️ Введи новый ID (число с минусом):",
        'channel_change_link': "✏️ Введи новую ссылку:",
        'channel_toggle_status': "🔄 Проверка теперь {status}",
        'channel_saved': "✅ Сохранено.",
        'channel_cancel': "❌ Отмена.",
        'back': "🔙 Назад",
    },
    'en': {
        'start': "🎬 Hi! I download videos without watermarks.\nSend a link from TikTok, YouTube, Instagram, VK or Likee.",
        'help': "📌 Send a video link – I'll download in best quality.",
        'not_link': "❌ Send a video link.",
        'unsupported': "❌ Supported: TikTok, YouTube, Instagram, VK, Likee.",
        'loading': "⏳ Downloading video...",
        'done': "✅ Done!",
        'error': "❌ Error: {}",
        'lang_changed': "🌐 Language changed",
        'lang_prompt': "Choose language:",
        'menu_lang': "🌐 Language",
        'menu_help': "❓ Help",
        'admin_panel': "👑 Admin panel",
        'stats': "📊 Statistics",
        'broadcast': "📨 Broadcast",
        'stats_text': "📊 Stats:\n👥 Users: {users}\n📥 Downloads: {downloads}\n\n🏆 Top 5:\n{top}",
        'broadcast_prompt': "Enter broadcast text (or /cancel):",
        'broadcast_sent': "✅ Sent to {count} users.",
        'broadcast_cancel': "❌ Cancelled.",
        'sub_required': "❌ Subscribe to our channel:",
        'sub_button': "📢 Subscribe",
        'check_sub': "✅ Check",
        'sub_success': "✅ Subscribed!",
        'sub_fail': "❌ Not subscribed.",
        'channel_settings': "📢 Channel settings",
        'channel_current': "ID: `{id}`\nLink: {link}\nCheck: {status}",
        'channel_change_id': "✏️ Enter new ID (negative number):",
        'channel_change_link': "✏️ Enter new link:",
        'channel_toggle_status': "🔄 Check is now {status}",
        'channel_saved': "✅ Saved.",
        'channel_cancel': "❌ Cancelled.",
        'back': "🔙 Back",
    },
    'de': {
        'start': "🎬 Hallo! Ich lade Videos ohne Wasserzeichen herunter.\nSende einen Link von TikTok, YouTube, Instagram, VK oder Likee.",
        'help': "📌 Sende einen Video-Link – ich lade in bester Qualität.",
        'not_link': "❌ Sende einen Video-Link.",
        'unsupported': "❌ Unterstützt: TikTok, YouTube, Instagram, VK, Likee.",
        'loading': "⏳ Lade Video herunter...",
        'done': "✅ Fertig!",
        'error': "❌ Fehler: {}",
        'lang_changed': "🌐 Sprache geändert",
        'lang_prompt': "Wähle Sprache:",
        'menu_lang': "🌐 Sprache",
        'menu_help': "❓ Hilfe",
        'admin_panel': "👑 Admin-Bereich",
        'stats': "📊 Statistik",
        'broadcast': "📨 Rundmail",
        'stats_text': "📊 Statistik:\n👥 Nutzer: {users}\n📥 Downloads: {downloads}\n\n🏆 Top 5:\n{top}",
        'broadcast_prompt': "Gib Rundmail-Text ein (oder /cancel):",
        'broadcast_sent': "✅ An {count} Nutzer gesendet.",
        'broadcast_cancel': "❌ Abgebrochen.",
        'sub_required': "❌ Abonniere unseren Kanal:",
        'sub_button': "📢 Abonnieren",
        'check_sub': "✅ Prüfen",
        'sub_success': "✅ Abonniert!",
        'sub_fail': "❌ Nicht abonniert.",
        'channel_settings': "📢 Kanaleinstellungen",
        'channel_current': "ID: `{id}`\nLink: {link}\nPrüfung: {status}",
        'channel_change_id': "✏️ Neue ID (negative Zahl):",
        'channel_change_link': "✏️ Neuen Link:",
        'channel_toggle_status': "🔄 Prüfung ist jetzt {status}",
        'channel_saved': "✅ Gespeichert.",
        'channel_cancel': "❌ Abgebrochen.",
        'back': "🔙 Zurück",
    }
}

def get_text(chat_id, key):
    lang = get_user_data(chat_id).get('lang', 'ru')
    return LANGUAGES.get(lang, LANGUAGES['ru']).get(key, key)

# ---------- ФУНКЦИЯ РАСКРЫТИЯ КОРОТКИХ ССЫЛОК ----------
def expand_tiktok_url(short_url):
    try:
        resp = requests.get(short_url, timeout=10, allow_redirects=True)
        return resp.url
    except:
        return short_url

# ---------- КЛАВИАТУРА ----------
def build_menu(chat_id):
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        KeyboardButton(get_text(chat_id, 'menu_lang')),
        KeyboardButton(get_text(chat_id, 'menu_help'))
    )
    if is_admin(chat_id):
        markup.add(KeyboardButton(get_text(chat_id, 'admin_panel')))
    return markup

# ---------- ОБРАБОТЧИКИ КОМАНД ----------
@bot.message_handler(commands=['start', 'help'])
def cmd_start(message):
    chat_id = message.chat.id
    bot.send_message(chat_id, get_text(chat_id, 'start'), reply_markup=build_menu(chat_id))

@bot.message_handler(commands=['cancel'])
def cmd_cancel(message):
    chat_id = message.chat.id
    if is_admin(chat_id):
        for key in ['broadcast_msg', 'awaiting_channel_id', 'awaiting_channel_link']:
            if key in all_data['settings']:
                del all_data['settings'][key]
                save_data(all_data)
        bot.send_message(chat_id, get_text(chat_id, 'channel_cancel'), reply_markup=build_menu(chat_id))
    else:
        bot.send_message(chat_id, "Не для тебя.")

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'menu_help'))
def menu_help(m):
    bot.send_message(m.chat.id, get_text(m.chat.id, 'help'), reply_markup=build_menu(m.chat.id))

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'menu_lang'))
def menu_lang(m):
    markup = InlineKeyboardMarkup(row_width=3)
    markup.add(
        InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru"),
        InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        InlineKeyboardButton("🇩🇪 Deutsch", callback_data="lang_de")
    )
    bot.send_message(m.chat.id, get_text(m.chat.id, 'lang_prompt'), reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'admin_panel'))
def menu_admin(m):
    if not is_admin(m.chat.id): return
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        KeyboardButton(get_text(m.chat.id, 'stats')),
        KeyboardButton(get_text(m.chat.id, 'broadcast')),
        KeyboardButton(get_text(m.chat.id, 'channel_settings')),
        KeyboardButton(get_text(m.chat.id, 'back'))
    )
    bot.send_message(m.chat.id, "👑 Админка:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'stats'))
def admin_stats(m):
    if not is_admin(m.chat.id): return
    users = all_data['users']
    total = len(users)
    downloads = sum(u.get('count', 0) for u in users.values())
    top = sorted(users.items(), key=lambda x: x[1].get('count', 0), reverse=True)[:5]
    top_text = "\n".join([f"{i+1}. {u[1].get('name','Unknown')} – {u[1].get('count',0)}" for i,u in enumerate(top)]) or "Нет данных"
    bot.send_message(m.chat.id, get_text(m.chat.id, 'stats_text').format(users=total, downloads=downloads, top=top_text), reply_markup=build_menu(m.chat.id))

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'broadcast'))
def admin_broadcast(m):
    if not is_admin(m.chat.id): return
    bot.send_message(m.chat.id, get_text(m.chat.id, 'broadcast_prompt'))
    all_data['settings']['broadcast_msg'] = True
    save_data(all_data)

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'channel_settings'))
def admin_channel_settings(m):
    if not is_admin(m.chat.id): return
    ch_id = get_setting('channel_id')
    ch_link = get_setting('channel_link')
    ch_enabled = get_setting('channel_check_enabled')
    status = "✅ Вкл" if ch_enabled else "❌ Выкл"
    text = get_text(m.chat.id, 'channel_current').format(id=ch_id, link=ch_link, status=status)
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("✏️ ID", callback_data="channel_change_id"),
        InlineKeyboardButton("✏️ Ссылка", callback_data="channel_change_link"),
        InlineKeyboardButton("🔄 Переключить", callback_data="channel_toggle"),
        InlineKeyboardButton("🔙 Назад", callback_data="admin_back")
    )
    bot.send_message(m.chat.id, text, reply_markup=markup, parse_mode='Markdown')

@bot.message_handler(func=lambda m: m.text == get_text(m.chat.id, 'back'))
def back_to_main(m):
    bot.send_message(m.chat.id, "Главное меню", reply_markup=build_menu(m.chat.id))

# ---------- CALLBACK ----------
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    chat_id = call.message.chat.id
    data = call.data

    if data.startswith('lang_'):
        lang = data.split('_')[1]
        user = get_user_data(chat_id)
        user['lang'] = lang
        save_user_data(chat_id, user)
        bot.answer_callback_query(call.id, get_text(chat_id, 'lang_changed'))
        bot.edit_message_text(get_text(chat_id, 'start'), chat_id, call.message.message_id, reply_markup=build_menu(chat_id))
        return

    if data == 'check_sub':
        channel_id = get_setting('channel_id')
        try:
            member = bot.get_chat_member(channel_id, chat_id)
            if member.status in ('left','kicked'):
                bot.answer_callback_query(call.id, get_text(chat_id, 'sub_fail'), show_alert=True)
            else:
                bot.answer_callback_query(call.id, get_text(chat_id, 'sub_success'), show_alert=True)
        except:
            bot.answer_callback_query(call.id, "Ошибка проверки", show_alert=True)
        return

    if data == 'admin_back':
        bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=None)
        bot.send_message(chat_id, "👑 Админка:", reply_markup=build_menu(chat_id))
        return

    if data == 'channel_change_id':
        bot.send_message(chat_id, get_text(chat_id, 'channel_change_id'))
        all_data['settings']['awaiting_channel_id'] = True
        save_data(all_data)
        bot.answer_callback_query(call.id)
        return

    if data == 'channel_change_link':
        bot.send_message(chat_id, get_text(chat_id, 'channel_change_link'))
        all_data['settings']['awaiting_channel_link'] = True
        save_data(all_data)
        bot.answer_callback_query(call.id)
        return

    if data == 'channel_toggle':
        new_status = not get_setting('channel_check_enabled')
        set_setting('channel_check_enabled', new_status)
        status_text = "включена" if new_status else "отключена"
        bot.answer_callback_query(call.id, get_text(chat_id, 'channel_toggle_status').format(status=status_text))
        ch_id = get_setting('channel_id')
        ch_link = get_setting('channel_link')
        ch_enabled = get_setting('channel_check_enabled')
        status = "✅ Вкл" if ch_enabled else "❌ Выкл"
        text = get_text(chat_id, 'channel_current').format(id=ch_id, link=ch_link, status=status)
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("✏️ ID", callback_data="channel_change_id"),
            InlineKeyboardButton("✏️ Ссылка", callback_data="channel_change_link"),
            InlineKeyboardButton("🔄 Переключить", callback_data="channel_toggle"),
            InlineKeyboardButton("🔙 Назад", callback_data="admin_back")
        )
        bot.edit_message_text(text, chat_id, call.message.message_id, reply_markup=markup, parse_mode='Markdown')
        return

# ---------- ОСНОВНОЙ ОБРАБОТЧИК (только видео) ----------
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    text = message.text
    if not text:
        return

    # Админские состояния
    if is_admin(chat_id):
        if all_data['settings'].get('awaiting_channel_id'):
            try:
                new_id = int(text.strip())
                set_setting('channel_id', new_id)
                bot.send_message(chat_id, get_text(chat_id, 'channel_saved'), reply_markup=build_menu(chat_id))
            except:
                bot.send_message(chat_id, "❌ Не число.")
            del all_data['settings']['awaiting_channel_id']
            save_data(all_data)
            return

        if all_data['settings'].get('awaiting_channel_link'):
            new_link = text.strip()
            if new_link.startswith(('https://t.me/', 't.me/')):
                set_setting('channel_link', new_link)
                bot.send_message(chat_id, get_text(chat_id, 'channel_saved'), reply_markup=build_menu(chat_id))
            else:
                bot.send_message(chat_id, "❌ Некорректная ссылка.")
            del all_data['settings']['awaiting_channel_link']
            save_data(all_data)
            return

        if all_data['settings'].get('broadcast_msg'):
            msg = text
            count = 0
            for uid in all_data['users']:
                try:
                    bot.send_message(int(uid), msg)
                    count += 1
                    time.sleep(0.05)
                except:
                    pass
            bot.send_message(chat_id, get_text(chat_id, 'broadcast_sent').format(count=count), reply_markup=build_menu(chat_id))
            del all_data['settings']['broadcast_msg']
            save_data(all_data)
            return

    # Проверка подписки
    if get_setting('channel_check_enabled'):
        try:
            member = bot.get_chat_member(get_setting('channel_id'), chat_id)
            if member.status in ('left','kicked'):
                markup = InlineKeyboardMarkup()
                markup.add(
                    InlineKeyboardButton(get_text(chat_id, 'sub_button'), url=get_setting('channel_link')),
                    InlineKeyboardButton(get_text(chat_id, 'check_sub'), callback_data='check_sub')
                )
                bot.reply_to(message, get_text(chat_id, 'sub_required'), reply_markup=markup)
                return
        except:
            pass

    # Проверяем, что это ссылка
    if not (text.startswith('http://') or text.startswith('https://')):
        bot.reply_to(message, get_text(chat_id, 'not_link'))
        return

    # Раскрываем короткие ссылки TikTok
    if 'vt.tiktok.com' in text:
        text = expand_tiktok_url(text)

    # Проверяем поддерживаемые домены
    supported = ['tiktok.com', 'youtube.com', 'youtu.be', 'instagram.com', 'vk.com', 'likee.com']
    if not any(d in text.lower() for d in supported):
        bot.reply_to(message, get_text(chat_id, 'unsupported'))
        return

    bot.reply_to(message, get_text(chat_id, 'loading'))

    try:
        # Скачиваем видео через yt-dlp
        unique_id = f"{chat_id}_{int(time.time())}"
        outtmpl = os.path.join(DOWNLOAD_DIR, f"{unique_id}.%(ext)s")
        ydl_opts = {
            'outtmpl': outtmpl,
            'quiet': True,
            'no_warnings': True,
            'ignoreerrors': True,
            'format': 'best[ext=mp4]/best',  # лучшее mp4 или любое другое
            'merge_output_format': 'mp4',
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([text])

        # Ищем скачанные файлы
        files = glob.glob(os.path.join(DOWNLOAD_DIR, f"{unique_id}.*"))
        if not files:
            bot.reply_to(message, get_text(chat_id, 'error').format("Файл не найден"))
            return

        for filepath in files:
            if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                with open(filepath, 'rb') as f:
                    # Отправляем как видео
                    bot.send_video(chat_id, f, caption=get_text(chat_id, 'done'))
                os.remove(filepath)
            else:
                bot.send_message(chat_id, get_text(chat_id, 'error').format("Файл повреждён"))

        # Обновляем статистику
        user_data = get_user_data(chat_id)
        user_data['count'] = user_data.get('count', 0) + 1
        user_data['last_use'] = int(time.time())
        if message.from_user.username:
            user_data['name'] = f"@{message.from_user.username}"
        elif message.from_user.first_name:
            user_data['name'] = message.from_user.first_name
        save_user_data(chat_id, user_data)

    except Exception as e:
        bot.reply_to(message, get_text(chat_id, 'error').format(str(e)))

# ---------- ЗАПУСК ----------
if __name__ == '__main__':
    print("Бот запущен (только видео)...")
    bot.infinity_polling()
