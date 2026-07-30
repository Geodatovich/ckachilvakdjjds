import os
import json
from telebot import TeleBot
from telebot.types import Message, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
import yt_dlp

# ---------- КОНФИГ ----------
BOT_TOKEN = "8600749498:AAFIISzHex52XzsP9NK0YuhKEDgkERhK29A"
ADMIN_ID = 8989976939
DOWNLOAD_DIR = "downloads"
DATA_FILE = "data.json"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

PROXY = None
if PROXY:
    from requests.sessions import Session
    session = Session()
    session.proxies = {"http": PROXY, "https": PROXY}
else:
    session = None

bot = TeleBot(BOT_TOKEN)
if session:
    bot.session = session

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

# ---------- ЯЗЫКИ ----------
LANGUAGES = {
    'ru': {
        'start': "🎬 Привет! Я скачиваю видео без водяных знаков.\nОтправь ссылку на видео с TikTok, YouTube, Instagram, VK или Likee.\n\nИспользуй кнопки внизу для управления.",
        'help': "📌 Как использовать:\n1. Отправь ссылку на видео\n2. Я скачаю и пришлю его без водяных знаков\n3. Для смены языка нажми кнопку «🌐 Язык»\n\nПоддерживаются: TikTok, YouTube, Instagram, VK, Likee.",
        'not_link': "❌ Отправь ссылку на видео.",
        'unsupported': "❌ Поддерживаются только TikTok, YouTube, Instagram, VK, Likee.",
        'loading': "⏳ Загружаю видео...",
        'done': "✅ Готово!",
        'error': "❌ Ошибка: {}",
        'lang_changed': "🌐 Язык изменён на русский",
        'lang_prompt': "Выбери язык:",
        'menu_lang': "🌐 Язык",
        'menu_help': "❓ Помощь",
        'admin_panel': "👑 Админ-панель",
        'stats': "📊 Статистика",
        'broadcast': "📨 Рассылка",
        'stats_text': "📊 Статистика бота:\n👥 Всего пользователей: {users}\n📥 Всего скачиваний: {downloads}\n\n🏆 Топ-5 по скачиваниям:\n{top}",
        'broadcast_prompt': "Введите текст для рассылки (или /cancel для отмены):",
        'broadcast_sent': "✅ Рассылка отправлена {count} пользователям.",
        'broadcast_cancel': "❌ Рассылка отменена.",
        'sub_required': "❌ Для скачивания видео подпишитесь на наш канал:",
        'sub_button': "📢 Подписаться",
        'check_sub': "✅ Проверить подписку",
        'sub_success': "✅ Подписка подтверждена! Теперь вы можете скачивать видео.",
        'sub_fail': "❌ Вы ещё не подписаны.",
        'channel_settings': "📢 Настройка канала",
        'channel_current': "Текущие настройки:\nID: `{id}`\nСсылка: {link}\nПроверка включена: {status}",
        'channel_change_id': "✏️ Введите новый ID канала (число с минусом):",
        'channel_change_link': "✏️ Введите новую ссылку на канал:",
        'channel_toggle_status': "🔄 Проверка подписки теперь {status}",
        'channel_saved': "✅ Настройки сохранены.",
        'channel_cancel': "❌ Отмена.",
    },
    'en': {
        'start': "🎬 Hi! I download videos without watermarks.\nSend a link from TikTok, YouTube, Instagram, VK or Likee.\n\nUse the buttons below to control.",
        'help': "📌 How to use:\n1. Send a video link\n2. I'll download and send it without watermarks\n3. To change language, press «🌐 Language»\n\nSupported: TikTok, YouTube, Instagram, VK, Likee.",
        'not_link': "❌ Send a video link.",
        'unsupported': "❌ Only TikTok, YouTube, Instagram, VK, Likee are supported.",
        'loading': "⏳ Downloading video...",
        'done': "✅ Done!",
        'error': "❌ Error: {}",
        'lang_changed': "🌐 Language changed to English",
        'lang_prompt': "Choose language:",
        'menu_lang': "🌐 Language",
        'menu_help': "❓ Help",
        'admin_panel': "👑 Admin panel",
        'stats': "📊 Statistics",
        'broadcast': "📨 Broadcast",
        'stats_text': "📊 Bot stats:\n👥 Total users: {users}\n📥 Total downloads: {downloads}\n\n🏆 Top 5 by downloads:\n{top}",
        'broadcast_prompt': "Enter broadcast message (or /cancel to abort):",
        'broadcast_sent': "✅ Broadcast sent to {count} users.",
        'broadcast_cancel': "❌ Broadcast cancelled.",
        'sub_required': "❌ To download videos, subscribe to our channel:",
        'sub_button': "📢 Subscribe",
        'check_sub': "✅ Check subscription",
        'sub_success': "✅ Subscription confirmed! Now you can download videos.",
        'sub_fail': "❌ You are not subscribed yet.",
        'channel_settings': "📢 Channel settings",
        'channel_current': "Current settings:\nID: `{id}`\nLink: {link}\nCheck enabled: {status}",
        'channel_change_id': "✏️ Enter new channel ID (negative number):",
        'channel_change_link': "✏️ Enter new channel link:",
        'channel_toggle_status': "🔄 Subscription check is now {status}",
        'channel_saved': "✅ Settings saved.",
        'channel_cancel': "❌ Cancelled.",
    },
    'de': {
        'start': "🎬 Hallo! Ich lade Videos ohne Wasserzeichen herunter.\nSende einen Link von TikTok, YouTube, Instagram, VK oder Likee.\n\nNutze die Tasten unten zur Steuerung.",
        'help': "📌 So geht's:\n1. Sende einen Video-Link\n2. Ich lade es herunter und sende es ohne Wasserzeichen\n3. Zum Sprachwechsel drücke «🌐 Sprache»\n\nUnterstützt: TikTok, YouTube, Instagram, VK, Likee.",
        'not_link': "❌ Sende einen Video-Link.",
        'unsupported': "❌ Nur TikTok, YouTube, Instagram, VK, Likee werden unterstützt.",
        'loading': "⏳ Lade Video herunter...",
        'done': "✅ Fertig!",
        'error': "❌ Fehler: {}",
        'lang_changed': "🌐 Sprache auf Deutsch geändert",
        'lang_prompt': "Wähle eine Sprache:",
        'menu_lang': "🌐 Sprache",
        'menu_help': "❓ Hilfe",
        'admin_panel': "👑 Admin-Bereich",
        'stats': "📊 Statistik",
        'broadcast': "📨 Rundmail",
        'stats_text': "📊 Bot-Statistik:\n👥 Benutzer insgesamt: {users}\n📥 Downloads insgesamt: {downloads}\n\n🏆 Top 5 nach Downloads:\n{top}",
        'broadcast_prompt': "Gib den Rundmail-Text ein (oder /cancel zum Abbrechen):",
        'broadcast_sent': "✅ Rundmail an {count} Benutzer gesendet.",
        'broadcast_cancel': "❌ Rundmail abgebrochen.",
        'sub_required': "❌ Um Videos herunterzuladen, abonniere unseren Kanal:",
        'sub_button': "📢 Abonnieren",
        'check_sub': "✅ Abo prüfen",
        'sub_success': "✅ Abo bestätigt! Jetzt kannst du Videos herunterladen.",
        'sub_fail': "❌ Du bist noch nicht abonniert.",
        'channel_settings': "📢 Kanaleinstellungen",
        'channel_current': "Aktuelle Einstellungen:\nID: `{id}`\nLink: {link}\nPrüfung aktiv: {status}",
        'channel_change_id': "✏️ Gib die neue Kanal-ID ein (negative Zahl):",
        'channel_change_link': "✏️ Gib den neuen Kanallink ein:",
        'channel_toggle_status': "🔄 Aboprüfung ist jetzt {status}",
        'channel_saved': "✅ Einstellungen gespeichert.",
        'channel_cancel': "❌ Abgebrochen.",
    },
    'es': {
        'start': "🎬 ¡Hola! Descargo videos sin marcas de agua.\nEnvía un enlace de TikTok, YouTube, Instagram, VK o Likee.\n\nUsa los botones de abajo para controlar.",
        'help': "📌 Cómo usar:\n1. Envía un enlace de video\n2. Lo descargaré y te lo enviaré sin marcas de agua\n3. Para cambiar idioma, pulsa «🌐 Idioma»\n\nSoportados: TikTok, YouTube, Instagram, VK, Likee.",
        'not_link': "❌ Envía un enlace de video.",
        'unsupported': "❌ Solo se admiten TikTok, YouTube, Instagram, VK, Likee.",
        'loading': "⏳ Descargando video...",
        'done': "✅ ¡Listo!",
        'error': "❌ Error: {}",
        'lang_changed': "🌐 Idioma cambiado a español",
        'lang_prompt': "Elige idioma:",
        'menu_lang': "🌐 Idioma",
        'menu_help': "❓ Ayuda",
        'admin_panel': "👑 Panel admin",
        'stats': "📊 Estadísticas",
        'broadcast': "📨 Envío masivo",
        'stats_text': "📊 Estadísticas del bot:\n👥 Usuarios totales: {users}\n📥 Descargas totales: {downloads}\n\n🏆 Top 5 por descargas:\n{top}",
        'broadcast_prompt': "Ingresa el texto para el envío masivo (o /cancel para cancelar):",
        'broadcast_sent': "✅ Envío masivo enviado a {count} usuarios.",
        'broadcast_cancel': "❌ Envío masivo cancelado.",
        'sub_required': "❌ Para descargar videos, suscríbete a nuestro canal:",
        'sub_button': "📢 Suscribirse",
        'check_sub': "✅ Verificar suscripción",
        'sub_success': "✅ Suscripción confirmada! Ahora puedes descargar videos.",
        'sub_fail': "❌ No estás suscrito aún.",
        'channel_settings': "📢 Configuración del canal",
        'channel_current': "Configuración actual:\nID: `{id}`\nEnlace: {link}\nVerificación activa: {status}",
        'channel_change_id': "✏️ Introduce el nuevo ID del canal (número negativo):",
        'channel_change_link': "✏️ Introduce el nuevo enlace del canal:",
        'channel_toggle_status': "🔄 La verificación de suscripción ahora está {status}",
        'channel_saved': "✅ Configuración guardada.",
        'channel_cancel': "❌ Cancelado.",
    },
    'fr': {
        'start': "🎬 Salut ! Je télécharge des vidéos sans filigrane.\nEnvoie un lien de TikTok, YouTube, Instagram, VK ou Likee.\n\nUtilise les boutons ci-dessous pour contrôler.",
        'help': "📌 Comment utiliser :\n1. Envoie un lien vidéo\n2. Je le téléchargerai et te l'enverrai sans filigrane\n3. Pour changer de langue, appuie sur «🌐 Langue»\n\nSupportés : TikTok, YouTube, Instagram, VK, Likee.",
        'not_link': "❌ Envoie un lien vidéo.",
        'unsupported': "❌ Seuls TikTok, YouTube, Instagram, VK, Likee sont pris en charge.",
        'loading': "⏳ Téléchargement de la vidéo...",
        'done': "✅ Terminé !",
        'error': "❌ Erreur : {}",
        'lang_changed': "🌐 Langue changée en français",
        'lang_prompt': "Choisis la langue :",
        'menu_lang': "🌐 Langue",
        'menu_help': "❓ Aide",
        'admin_panel': "👑 Panneau admin",
        'stats': "📊 Statistiques",
        'broadcast': "📨 Diffusion",
        'stats_text': "📊 Statistiques du bot :\n👥 Utilisateurs total : {users}\n📥 Téléchargements total : {downloads}\n\n🏆 Top 5 par téléchargements :\n{top}",
        'broadcast_prompt': "Entrez le message à diffuser (ou /cancel pour annuler) :",
        'broadcast_sent': "✅ Diffusion envoyée à {count} utilisateurs.",
        'broadcast_cancel': "❌ Diffusion annulée.",
        'sub_required': "❌ Pour télécharger des vidéos, abonnez-vous à notre chaîne :",
        'sub_button': "📢 S'abonner",
        'check_sub': "✅ Vérifier l'abonnement",
        'sub_success': "✅ Abonnement confirmé ! Vous pouvez maintenant télécharger des vidéos.",
        'sub_fail': "❌ Vous n'êtes pas encore abonné.",
        'channel_settings': "📢 Paramètres de la chaîne",
        'channel_current': "Paramètres actuels :\nID : `{id}`\nLien : {link}\nVérification activée : {status}",
        'channel_change_id': "✏️ Entrez le nouvel ID de la chaîne (nombre négatif) :",
        'channel_change_link': "✏️ Entrez le nouveau lien de la chaîne :",
        'channel_toggle_status': "🔄 La vérification d'abonnement est maintenant {status}",
        'channel_saved': "✅ Paramètres enregistrés.",
        'channel_cancel': "❌ Annulé.",
    }
}

# ---------- ВСПОМОГАТЕЛЬНЫЕ ----------
def get_user_lang(chat_id):
    data = get_user_data(chat_id)
    return data['lang']

def set_user_lang(chat_id, lang):
    data = get_user_data(chat_id)
    data['lang'] = lang
    save_user_data(chat_id, data)

def increment_user_downloads(chat_id):
    data = get_user_data(chat_id)
    data['count'] += 1
    data['last_use'] = 0
    save_user_data(chat_id, data)

# ---------- ПРОВЕРКА ПОДПИСКИ ----------
def check_subscription(user_id):
    if not get_setting('channel_check_enabled'):
        return True
    try:
        channel_id = get_setting('channel_id')
        member = bot.get_chat_member(channel_id, user_id)
        return member.status in ['member', 'administrator', 'creator']
    except Exception as e:
        print(f"[Ошибка проверки подписки] {e}")
        return False

def subscription_keyboard(lang):
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton(LANGUAGES[lang]['sub_button'], url=get_setting('channel_link')),
        InlineKeyboardButton(LANGUAGES[lang]['check_sub'], callback_data='check_sub')
    )
    return markup

# ---------- КЛАВИАТУРЫ ----------
def main_menu(lang):
    markup = ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    btn_lang = KeyboardButton(LANGUAGES[lang]['menu_lang'])
    btn_help = KeyboardButton(LANGUAGES[lang]['menu_help'])
    markup.add(btn_lang, btn_help)
    return markup

def admin_menu(lang):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton(LANGUAGES[lang]['stats'], callback_data='admin_stats'),
        InlineKeyboardButton(LANGUAGES[lang]['broadcast'], callback_data='admin_broadcast'),
        InlineKeyboardButton(LANGUAGES[lang]['channel_settings'], callback_data='admin_channel')
    )
    return markup

def channel_settings_keyboard(lang):
    markup = InlineKeyboardMarkup(row_width=2)
    markup.add(
        InlineKeyboardButton("✏️ ID канала", callback_data='channel_change_id'),
        InlineKeyboardButton("✏️ Ссылка", callback_data='channel_change_link'),
        InlineKeyboardButton("🔄 Вкл/Выкл проверку", callback_data='channel_toggle'),
        InlineKeyboardButton("🔙 Назад", callback_data='admin_back')
    )
    return markup

# ---------- ОБРАБОТЧИКИ ----------
@bot.message_handler(commands=['start'])
def start_cmd(message: Message):
    chat_id = message.chat.id
    lang = get_user_lang(chat_id)
    bot.send_message(chat_id, LANGUAGES[lang]['start'], reply_markup=main_menu(lang))

@bot.message_handler(commands=['admin'])
def admin_cmd(message: Message):
    chat_id = message.chat.id
    if chat_id != ADMIN_ID:
        bot.reply_to(message, "❌ У вас нет прав администратора.")
        return
    lang = get_user_lang(chat_id)
    bot.send_message(chat_id, "👑 Админ-панель", reply_markup=admin_menu(lang))

@bot.message_handler(commands=['stats'])
def stats_cmd(message: Message):
    chat_id = message.chat.id
    if chat_id != ADMIN_ID:
        bot.reply_to(message, "❌ У вас нет прав администратора.")
        return
    lang = get_user_lang(chat_id)
    users_count = len(all_data['users'])
    total_downloads = sum(user['count'] for user in all_data['users'].values())
    sorted_users = sorted(all_data['users'].items(), key=lambda x: x[1]['count'], reverse=True)[:5]
    top_lines = []
    for i, (uid, data) in enumerate(sorted_users, 1):
        top_lines.append(f"{i}. ID {uid} — {data['count']} скачиваний")
    top_text = "\n".join(top_lines) if top_lines else "—"
    stats_text = LANGUAGES[lang]['stats_text'].format(users=users_count, downloads=total_downloads, top=top_text)
    bot.send_message(chat_id, stats_text)

@bot.message_handler(commands=['broadcast'])
def broadcast_cmd(message: Message):
    chat_id = message.chat.id
    if chat_id != ADMIN_ID:
        bot.reply_to(message, "❌ У вас нет прав администратора.")
        return
    lang = get_user_lang(chat_id)
    bot.send_message(chat_id, LANGUAGES[lang]['broadcast_prompt'])
    bot.register_next_step_handler(message, broadcast_process)

def broadcast_process(message: Message):
    chat_id = message.chat.id
    if message.text == '/cancel':
        lang = get_user_lang(chat_id)
        bot.send_message(chat_id, LANGUAGES[lang]['broadcast_cancel'])
        return
    text = message.text
    count = 0
    for uid in all_data['users'].keys():
        try:
            bot.send_message(int(uid), text)
            count += 1
        except:
            pass
    lang = get_user_lang(chat_id)
    bot.send_message(chat_id, LANGUAGES[lang]['broadcast_sent'].format(count=count))

@bot.message_handler(func=lambda msg: msg.text in [LANGUAGES[lang]['menu_lang'] for lang in LANGUAGES] + [LANGUAGES[lang]['menu_help'] for lang in LANGUAGES])
def menu_buttons(message: Message):
    chat_id = message.chat.id
    lang = get_user_lang(chat_id)
    text = message.text
    if text == LANGUAGES[lang]['menu_lang']:
        inline = InlineKeyboardMarkup(row_width=2)
        inline.add(
            InlineKeyboardButton('🇷🇺 Русский', callback_data='lang_ru'),
            InlineKeyboardButton('🇬🇧 English', callback_data='lang_en'),
            InlineKeyboardButton('🇩🇪 Deutsch', callback_data='lang_de'),
            InlineKeyboardButton('🇪🇸 Español', callback_data='lang_es'),
            InlineKeyboardButton('🇫🇷 Français', callback_data='lang_fr')
        )
        bot.send_message(chat_id, LANGUAGES[lang]['lang_prompt'], reply_markup=inline)
    elif text == LANGUAGES[lang]['menu_help']:
        bot.send_message(chat_id, LANGUAGES[lang]['help'])

@bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))
def language_callback(call):
    chat_id = call.message.chat.id
    lang_code = call.data.split('_')[1]
    set_user_lang(chat_id, lang_code)
    new_lang = get_user_lang(chat_id)
    bot.edit_message_text(LANGUAGES[new_lang]['lang_changed'], chat_id, call.message.message_id)
    bot.send_message(chat_id, LANGUAGES[new_lang]['start'], reply_markup=main_menu(new_lang))

@bot.callback_query_handler(func=lambda call: call.data.startswith('admin_'))
def admin_callback(call):
    chat_id = call.message.chat.id
    if chat_id != ADMIN_ID:
        bot.answer_callback_query(call.id, "❌ Нет прав", show_alert=True)
        return
    lang = get_user_lang(chat_id)
    if call.data == 'admin_stats':
        users_count = len(all_data['users'])
        total_downloads = sum(user['count'] for user in all_data['users'].values())
        sorted_users = sorted(all_data['users'].items(), key=lambda x: x[1]['count'], reverse=True)[:5]
        top_lines = []
        for i, (uid, data) in enumerate(sorted_users, 1):
            top_lines.append(f"{i}. ID {uid} — {data['count']} скачиваний")
        top_text = "\n".join(top_lines) if top_lines else "—"
        stats_text = LANGUAGES[lang]['stats_text'].format(users=users_count, downloads=total_downloads, top=top_text)
        bot.send_message(chat_id, stats_text)
    elif call.data == 'admin_broadcast':
        bot.send_message(chat_id, LANGUAGES[lang]['broadcast_prompt'])
        bot.register_next_step_handler(call.message, broadcast_process)
    elif call.data == 'admin_channel':
        show_channel_settings(call.message)
    elif call.data == 'admin_back':
        bot.edit_message_text("👑 Админ-панель", chat_id, call.message.message_id, reply_markup=admin_menu(lang))
    elif call.data == 'channel_change_id':
        bot.edit_message_text("✏️ Введите новый ID канала (число с минусом):", chat_id, call.message.message_id)
        bot.register_next_step_handler(call.message, process_channel_id)
    elif call.data == 'channel_change_link':
        bot.edit_message_text("✏️ Введите новую ссылку на канал:", chat_id, call.message.message_id)
        bot.register_next_step_handler(call.message, process_channel_link)
    elif call.data == 'channel_toggle':
        new_status = not get_setting('channel_check_enabled')
        set_setting('channel_check_enabled', new_status)
        status_text = "включена" if new_status else "отключена"
        bot.answer_callback_query(call.id, f"Проверка {status_text}")
        show_channel_settings(call.message)

@bot.callback_query_handler(func=lambda call: call.data == 'check_sub')
def check_sub_callback(call):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    lang = get_user_lang(chat_id)
    if check_subscription(user_id):
        bot.answer_callback_query(call.id, "✅ Подписка подтверждена!")
        bot.edit_message_text(LANGUAGES[lang]['sub_success'], chat_id, call.message.message_id)
        bot.send_message(chat_id, LANGUAGES[lang]['start'], reply_markup=main_menu(lang))
    else:
        bot.answer_callback_query(call.id, LANGUAGES[lang]['sub_fail'], show_alert=True)

def show_channel_settings(message):
    chat_id = message.chat.id
    lang = get_user_lang(chat_id)
    status = "включена" if get_setting('channel_check_enabled') else "отключена"
    text = LANGUAGES[lang]['channel_current'].format(
        id=get_setting('channel_id'),
        link=get_setting('channel_link'),
        status=status
    )
    bot.edit_message_text(text, chat_id, message.message_id, parse_mode='Markdown', reply_markup=channel_settings_keyboard(lang))

def process_channel_id(message):
    chat_id = message.chat.id
    lang = get_user_lang(chat_id)
    try:
        new_id = int(message.text.strip())
        if new_id >= 0:
            bot.reply_to(message, "❌ ID канала должен быть отрицательным (начинаться с -100).")
            return
        set_setting('channel_id', new_id)
        bot.reply_to(message, LANGUAGES[lang]['channel_saved'])
        bot.send_message(chat_id, "👑 Админ-панель", reply_markup=admin_menu(lang))
    except ValueError:
        bot.reply_to(message, "❌ Некорректный ID. Введите число.")

def process_channel_link(message):
    chat_id = message.chat.id
    lang = get_user_lang(chat_id)
    new_link = message.text.strip()
    if not new_link.startswith('http'):
        bot.reply_to(message, "❌ Ссылка должна начинаться с http:// или https://")
        return
    set_setting('channel_link', new_link)
    bot.reply_to(message, LANGUAGES[lang]['channel_saved'])
    bot.send_message(chat_id, "👑 Админ-панель", reply_markup=admin_menu(lang))

# ---------- ОБРАБОТЧИК ВИДЕО ----------
@bot.message_handler(func=lambda msg: msg.text and (msg.text.startswith('http://') or msg.text.startswith('https://')))
def handle_video_link(message: Message):
    chat_id = message.chat.id
    lang = get_user_lang(chat_id)
    text = message.text.strip()

    if not check_subscription(chat_id):
        bot.reply_to(message, LANGUAGES[lang]['sub_required'], reply_markup=subscription_keyboard(lang))
        return

    domains = ['tiktok.com', 'youtube.com', 'youtu.be', 'instagram.com',
               'vk.com', 'vkontakte.ru', 'likee.com', 'likee.video']
    if not any(domain in text for domain in domains):
        bot.reply_to(message, LANGUAGES[lang]['unsupported'])
        return

    status_msg = bot.reply_to(message, LANGUAGES[lang]['loading'])

    ydl_opts = {
        'outtmpl': f'{DOWNLOAD_DIR}/%(title)s.%(ext)s',
        'quiet': True,
        'no_warnings': True,
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'merge_output_format': 'mp4',
        'postprocessors': [{'key': 'FFmpegVideoConvertor', 'preferedformat': 'mp4'}],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(text, download=True)
            filename = ydl.prepare_filename(info)
            if not os.path.exists(filename):
                for f in os.listdir(DOWNLOAD_DIR):
                    if f.startswith(info.get('title', '')):
                        filename = os.path.join(DOWNLOAD_DIR, f)
                        break

        with open(filename, 'rb') as f:
            bot.send_video(chat_id, f, caption=LANGUAGES[lang]['done'])

        os.remove(filename)
        bot.delete_message(chat_id, status_msg.message_id)
        increment_user_downloads(chat_id)

    except Exception as e:
        bot.edit_message_text(LANGUAGES[lang]['error'].format(str(e)), chat_id, status_msg.message_id)

# ---------- ЗАПУСК ----------
if __name__ == "__main__":
    print("Бот запущен с проверкой подписки на канал и админ-панелью.")
    bot.infinity_polling()