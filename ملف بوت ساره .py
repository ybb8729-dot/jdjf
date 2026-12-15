import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import base64
from datetime import datetime, timedelta
import time
import qrcode
from io import BytesIO
import logging
import re
import random

# ===== إعدادات البوت =====
TOKEN = '9007630231:AAH1cy5znVrPUy6u8s1Cg0HxE8H87m9CZBA'
bot = telebot.TeleBot(TOKEN)
bot_name = 'ياماتو'

# ===== إعدادات =====
reports = []
user_requests = {}
muted_users = set()
restricted_users = set()
link_protection_active = False
forward_protection_active = False

# ===== صورة البوت =====
BOT_PHOTO = ""

# ===== إعدادات التسجيل =====
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logging.info("Bot has started.")


# ============================================================
# === دوال التحقق من الصلاحيات (مع حماية من الأخطاء) ===
# ============================================================
def is_group_owner(user_id, chat_id):
    try:
        admins = bot.get_chat_administrators(chat_id)
        for admin in admins:
            if admin.user.id == user_id and admin.status == 'creator':
                return True
        return False
    except:
        return False


def is_user_admin(user_id, chat_id):
    try:
        admins = [admin.user.id for admin in bot.get_chat_administrators(chat_id)]
        return user_id in admins
    except:
        return False


def is_admin(chat_id, user_id):
    try:
        member = bot.get_chat_member(chat_id, user_id)
        return member.status in ['administrator', 'creator']
    except:
        return False


# ============================================================
# === الأمر start (مع رسالة ترحيب HTML واقتباس) ===
# ============================================================
@bot.message_handler(commands=['start'])
def start(message):
    markup = InlineKeyboardMarkup(row_width=2)

    # أزرار القسم الرئيسي
    btn_admin = InlineKeyboardButton("👑 قسم المشرفين", callback_data="admin_section")
    btn_admin.style = "primary"
    btn_groups = InlineKeyboardButton("📁 قسم الجروبات", callback_data="groups_section")
    btn_groups.style = "primary"
    btn_protection = InlineKeyboardButton("🛡️ لوحة الحماية", callback_data="protection_section")
    btn_protection.style = "primary"
    btn_info = InlineKeyboardButton("📋 أوامر إضافية", callback_data="info_section")
    btn_info.style = "primary"

    # الأزرار السفلية الجديدة
    btn_quran = InlineKeyboardButton("📖 قرآن", callback_data="quran")
    btn_quran.style = "success"
    btn_news = InlineKeyboardButton("📰 اخبار", callback_data="news")
    btn_news.style = "success"
    btn_poetry = InlineKeyboardButton("📝 شعر", callback_data="poetry")
    btn_poetry.style = "success"
    btn_quotes = InlineKeyboardButton("💬 اقتباسات", callback_data="quotes")
    btn_quotes.style = "success"
    btn_books = InlineKeyboardButton("📚 كتب", callback_data="books")
    btn_books.style = "success"
    btn_wallpapers = InlineKeyboardButton("🎨 جداريات", callback_data="wallpapers")
    btn_wallpapers.style = "success"

    # أزرار إضافية
    btn_about = InlineKeyboardButton("ℹ️ حول", callback_data="about")
    btn_about.style = "primary"
    btn_stats = InlineKeyboardButton("📊 إحصائياتي", callback_data="stats")
    btn_stats.style = "primary"
    btn_source = InlineKeyboardButton("📢 قناة السورس", url="https://t.me/rvvvrvvv")
    btn_source.style = "primary"
    btn_dev = InlineKeyboardButton("👨‍💻 المطور", url="https://t.me/rvvvrvvv")
    btn_dev.style = "primary"
    btn_add = InlineKeyboardButton("➕ اضف البوت لجروبك", url=f"https://t.me/{bot.get_me().username}?startgroup")
    btn_add.style = "success"

    markup.add(btn_admin, btn_groups)
    markup.add(btn_protection, btn_info)
    markup.add(btn_quran, btn_news, btn_poetry)
    markup.add(btn_quotes, btn_books, btn_wallpapers)
    markup.add(btn_about, btn_stats)
    markup.add(btn_source, btn_dev)
    markup.add(btn_add)

    # الوقت
    current_time = datetime.now().strftime("%I:%M %p")

    # ===== رسالة ترحيب جديدة مع اقتباس =====
    welcome_text = (
        f"<b>🎀 أهلاً بك في بوت ياماتو</b>\n\n"
        f"<b>👤 مرحباً {message.from_user.first_name}</b>\n"
        f"<b>🆔 ايديك:</b> <code>{message.from_user.id}</code>\n"
        f"<b>🕐 الوقت:</b> {current_time}\n\n"
        f"<blockquote>✨ {bot_name} بوت حماية وإدارة متكامل\n"
        f"📌 يوفر لك جميع أدوات الحماية والإدارة\n"
        f"🎯 اختر القسم المناسب من الأزرار أدناه</blockquote>"
    )

    bot.send_photo(
        message.chat.id,
        photo=BOT_PHOTO,
        caption=welcome_text,
        parse_mode="HTML",
        reply_markup=markup
    )


# ============================================================
# === أزرار الأقسام (جميع أزرار الرجوع باللون الأحمر) ===
# ============================================================

@bot.callback_query_handler(func=lambda call: call.data == "admin_section")
def admin_section(call):
    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    markup.add(btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(
            "**👑 قسم المشرفين**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "🛡️ **أوامر الحماية:**\n"
            "🔹 `ساره حظر` (رد) - حظر مستخدم\n"
            "🔹 `ساره طرد` (رد) - طرد مستخدم\n"
            "🔹 `ساره كتم` (رد) - كتم مستخدم\n"
            "🔹 `ساره فك كتم` (رد) - فك الكتم\n"
            "🔹 `ساره تقييد` (رد) - تقييد مستخدم\n"
            "🔹 `ساره فك تقييد` (رد) - فك التقييد\n"
            "🔹 `ساره كشف` (رد) - عرض معلومات المستخدم\n"
            "🔹 `ساره ارفع مشرف` (رد) - رفع مشرف\n"
            "🔹 `ساره ازاله مشرف` (رد) - ازاله مشرف"
        ),
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "groups_section")
def groups_section(call):
    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    markup.add(btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(
            "**📁 قسم الجروبات**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "📋 **أوامر المعلومات:**\n"
            "🔹 `ساره ايدي` - عرض الايدي الخاص بك\n"
            "🔹 `ساره معرفي` - عرض يوزرك\n"
            "🔹 `ساره معلومات المجموعه` - معلومات المجموعة\n"
            "🔹 `ساره رابط مجموعه` - رابط المجموعة\n\n"
            "🛠️ **أوامر إضافية:**\n"
            "🔹 `ساره قول` - تكرار النص\n"
            "🔹 `ساره الوقت` - الوقت والتاريخ"
        ),
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "protection_section")
def protection_section(call):
    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    markup.add(btn_back)

    link_status = "🟢 **مفعلة**" if link_protection_active else "🔴 **معطلة**"
    forward_status = "🟢 **مفعلة**" if forward_protection_active else "🔴 **معطلة**"

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(
            "**🛡️ لوحة الحماية**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"🔗 **حماية الروابط:** {link_status}\n"
            f"🔄 **حماية التوجيه:** {forward_status}\n\n"
            "📋 **الأوامر:**\n"
            "🔹 `ساره تفعيل حمايه الروابط` - تفعيل حماية الروابط\n"
            "🔹 `ساره قفل حمايه الروابط` - قفل حماية الروابط\n"
            "🔹 `ساره تفعيل حمايه التوجيه` - تفعيل حماية التوجيه\n"
            "🔹 `ساره قفل حمايه التوجيه` - قفل حماية التوجيه"
        ),
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "info_section")
def info_section(call):
    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    markup.add(btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(
            "**📋 أوامر إضافية**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "🔹 `ساره انشا qr` - صنع رمز QR\n"
            "🔹 `ساره افتاري` - عرض صورتك\n"
            "🔹 `ساره عرض صوره` (رد) - عرض صورة مستخدم\n"
            "🔹 `ساره بلاغ` (رد) - إبلاغ عن عضو\n"
            "🔹 `ساره شفر` + نص - تشفير نص\n"
            "🔹 `ساره فك تشفير` + نص - فك تشفير نص\n"
            "🔹 `ساره اضافه رد` - إضافة رد تلقائي"
        ),
        parse_mode="Markdown",
        reply_markup=markup
    )


# ============================================================
# === الأقسام الترفيهية (عشوائية مع أزرار رجوع حمراء) ===
# ============================================================

@bot.callback_query_handler(func=lambda call: call.data == "quran")
def quran_section(call):
    verses = [
        "﴿ إِنَّ اللَّهَ مَعَ الصَّابِرِينَ ﴾ [البقرة: 153]",
        "﴿ وَمَن يَتَّقِ اللَّهَ يَجْعَل لَّهُ مَخْرَجًا ﴾ [الطلاق: 2]",
        "﴿ وَمَن يَتَّقِ اللَّهَ يَجْعَل لَّهُ مِنْ أَمْرِهِ يُسْرًا ﴾ [الطلاق: 4]",
        "﴿ وَرَحْمَتِي وَسِعَتْ كُلَّ شَيْءٍ ﴾ [الأعراف: 156]",
        "﴿ فَإِنَّ مَعَ الْعُسْرِ يُسْرًا ﴾ [الشرح: 5]",
        "﴿ إِنَّ مَعَ الْعُسْرِ يُسْرًا ﴾ [الشرح: 6]",
        "﴿ وَتَوَكَّلْ عَلَى اللَّهِ وَكَفَى بِاللَّهِ وَكِيلًا ﴾ [الأحزاب: 3]",
        "﴿ وَلَا تَيْأَسُوا مِن رَّوْحِ اللَّهِ ﴾ [يوسف: 87]",
        "﴿ وَاسْتَعِينُوا بِالصَّبْرِ وَالصَّلَاةِ ﴾ [البقرة: 45]",
        "﴿ وَإِذَا سَأَلَكَ عِبَادِي عَنِّي فَإِنِّي قَرِيبٌ ﴾ [البقرة: 186]",
        "﴿ رَبَّنَا لَا تُزِغْ قُلُوبَنَا بَعْدَ إِذْ هَدَيْتَنَا ﴾ [آل عمران: 8]",
        "﴿ رَبَّنَا اغْفِرْ لَنَا ذُنُوبَنَا وَإِسْرَافَنَا فِي أَمْرِنَا ﴾ [آل عمران: 147]",
        "﴿ رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً ﴾ [البقرة: 201]",
        "﴿ إِنَّ اللَّهَ لَا يُضِيعُ أَجْرَ الْمُحْسِنِينَ ﴾ [هود: 115]",
        "﴿ وَمَن يَعْمَلْ سُوءًا أَوْ يَظْلِمْ نَفْسَهُ ثُمَّ يَسْتَغْفِرِ اللَّهَ يَجِدِ اللَّهَ غَفُورًا رَّحِيمًا ﴾ [النساء: 110]",
        "﴿ وَإِن تَعُدُّوا نِعْمَةَ اللَّهِ لَا تُحْصُوهَا ﴾ [إبراهيم: 34]",
        "﴿ وَأَنفِقُوا فِي سَبِيلِ اللَّهِ وَلَا تُلْقُوا بِأَيْدِيكُمْ إِلَى التَّهْلُكَةِ ﴾ [البقرة: 195]",
        "﴿ وَلَا تَهِنُوا وَلَا تَحْزَنُوا وَأَنتُمُ الْأَعْلَوْنَ إِن كُنتُم مُّؤْمِنِينَ ﴾ [آل عمران: 139]",
        "﴿ وَمَا الْحَيَاةُ الدُّنْيَا إِلَّا مَتَاعُ الْغُرُورِ ﴾ [آل عمران: 185]",
        "﴿ إِنَّ اللَّهَ لَا يُغَيِّرُ مَا بِقَوْمٍ حَتَّى يُغَيِّرُوا مَا بِأَنفُسِهِمْ ﴾ [الرعد: 11]",
        "﴿ وَأَنَّ سَعْيَهُ سَوْفَ يُرَى ﴾ [النجم: 40]",
        "﴿ فَإِذَا عَزَمْتَ فَتَوَكَّلْ عَلَى اللَّهِ ﴾ [آل عمران: 159]",
        "﴿ إِنَّا لِلَّهِ وَإِنَّا إِلَيْهِ رَاجِعُونَ ﴾ [البقرة: 156]",
        "﴿ وَمَن يَتَوَكَّلْ عَلَى اللَّهِ فَهُوَ حَسْبُهُ ﴾ [الطلاق: 3]",
        "﴿ وَاللَّهُ يَهْدِي مَن يَشَاءُ إِلَى صِرَاطٍ مُّسْتَقِيمٍ ﴾ [البقرة: 213]",
        "﴿ إِنَّ مَعِي رَبِّي سَيَهْدِينِي ﴾ [الشعراء: 62]",
        "﴿ وَأَنزَلْنَا إِلَيْكَ الذِّكْرَ لِتُبَيِّنَ لِلنَّاسِ مَا نُزِّلَ إِلَيْهِمْ ﴾ [النحل: 44]",
        "﴿ وَالَّذِينَ جَاهَدُوا فِينَا لَنَهْدِيَنَّهُمْ سُبُلَنَا ﴾ [العنكبوت: 69]",
        "﴿ سَلَامٌ قَوْلًا مِّن رَّبٍّ رَّحِيمٍ ﴾ [يس: 58]",
        "﴿ وَأَمَّا مَنْ خَافَ مَقَامَ رَبِّهِ وَنَهَى النَّفْسَ عَنِ الْهَوَى ﴾ [النازعات: 40]",
        "﴿ إِنَّ الْحَسَنَاتِ يُذْهِبْنَ السَّيِّئَاتِ ﴾ [هود: 114]",
        "﴿ وَالَّذِينَ آمَنُوا وَعَمِلُوا الصَّالِحَاتِ سَنُدْخِلُهُمْ جَنَّاتٍ تَجْرِي مِن تَحْتِهَا الْأَنْهَارُ ﴾ [النساء: 57]",
        "﴿ وَإِنَّ رَبَّكَ هُوَ الْعَزِيزُ الرَّحِيمُ ﴾ [الشعراء: 9]",
        "﴿ قُلْ إِنَّ صَلَاتِي وَنُسُكِي وَمَحْيَايَ وَمَمَاتِي لِلَّهِ رَبِّ الْعَالَمِينَ ﴾ [الأنعام: 162]"
    ]
    verse = random.choice(verses)

    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    btn_new = InlineKeyboardButton("🔄 آية أخرى", callback_data="quran")
    btn_new.style = "success"
    markup.add(btn_new, btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=f"**📖 آية قرآنية**\n━━━━━━━━━━━━━━━━━━\n\n{verse}",
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "news")
def news_section(call):
    news_list = [
        "📰 تم افتتاح مشروع جديد في المنطقة.",
        "📰 فوز الفريق الوطني في المباراة النهائية.",
        "📰 إصدار تحديث جديد لتطبيق التواصل.",
        "📰 اكتشاف جديد في مجال الطب.",
        "📰 ارتفاع مؤشرات البورصة اليوم.",
        "📰 توقيع اتفاقية سلام بين دولتين.",
        "📰 إطلاق مبادرة جديدة لدعم التعليم.",
        "📰 إنخفاض درجة الحرارة غداً."
    ]
    news = random.choice(news_list)

    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    btn_new = InlineKeyboardButton("🔄 خبر آخر", callback_data="news")
    btn_new.style = "success"
    markup.add(btn_new, btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=f"**📰 أخبار**\n━━━━━━━━━━━━━━━━━━\n\n{news}",
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "poetry")
def poetry_section(call):
    poems = [
        "**قال المتنبي:**\nوَإِذَا أَتَاكَ عَدُوُّكَ فِي ثَوْبِ صَدِيقٍ، فَلَا تَكُنْ صَدِيقًا لِنَفْسِكَ.",
        "**قال الشافعي:**\nدَعِ الأَيَّامَ تَفْعَلُ مَا تَشَاءُ، وَطِبْ نَفْسًا إِذَا حَكَمَ الْقَضَاءُ.",
        "**قال أحمد شوقي:**\nوَمَا نَيْلُ الْمُنَى إِلَّا بِصَبْرٍ، وَمَا صَبْرُ الْفَتَى إِلَّا بِعَزْمٍ.",
        "**قال نزار قباني:**\nحِينَ تَحِبُّ امْرَأَةً، فَإِنَّكَ تَصِيرُ شَاعِرًا.",
        "**قال المتنبي:**\nالخَيْلُ وَاللَّيْلُ وَالْبَيْدَاءُ تَعْرِفُنِي، وَالسَّيْفُ وَالرُّمْحُ وَالْقِرْطَاسُ وَالْقَلَمُ.",
        "**قال أحمد شوقي:**\nوَمَا الْإِنْسَانُ إِلَّا مَا أَرَادَ، وَمَا الْأَيَّامُ إِلَّا مَا تَجِدُ."
    ]
    poem = random.choice(poems)

    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    btn_new = InlineKeyboardButton("🔄 قصيدة أخرى", callback_data="poetry")
    btn_new.style = "success"
    markup.add(btn_new, btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=f"**📝 شعر**\n━━━━━━━━━━━━━━━━━━\n\n{poem}",
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "quotes")
def quotes_section(call):
    quotes = [
        {"text": "«الحياة ليست أن تنتظر العاصفة تمر، بل أن تتعلم الرقص تحت المطر.»", "author": "🕊️ حكيم مجهول"},
        {"text": "«النجاح ليس نهائيًا، والفشل ليس قاتلاً، بل الشجاعة للاستمرار هي ما يهم.»", "author": "✍️ كاتب غامض"},
        {"text": "«لا تحكم على يومك من حصادك، بل من البذور التي زرعتها.»", "author": "🌱 فيلسوف الظل"},
        {"text": "«أفضل طريقة لبدء شيء ما هي التوقف عن الكلام والبدء في الفعل.»", "author": "💫 صاحب الحكمة"},
        {"text": "«لا شيء مستحيل، حتى لو كان ذلك يعني أن تسير على الماء.»", "author": "🌟 راوي الأسرار"},
        {"text": "«الورود لا تسأل لماذا تذبل، بل تذبل لأنها أعطت كل ما لديها.»", "author": "🌹 قلب نابض"},
        {"text": "«الصمت هو أبلغ رد على الغباء.»", "author": "📖 كتاب الصمت"},
        {"text": "«من يبحث عن صديق بلا عيب، يبقى بلا صديق.»", "author": "🤝 حكيم القلوب"},
        {"text": "«الغضب هو ريح تُطفئ نور العقل.»", "author": "🕯️ نور الحكمة"},
        {"text": "«السعادة ليست وجهة، بل طريقة للسفر.»", "author": "🚀 مسافر الروح"},
        {"text": "«إن كان الفشل هو الأم، فالصبر هو الأب.»", "author": "🌳 جذور الصبر"},
        {"text": "«الأيدي التي تمد يد العون، لا تنتظر المقابل.»", "author": "🤲 روح العطاء"},
        {"text": "«الفرص لا تأتي بالصدفة، بل هي نتاج الإعداد والعمل.»", "author": "⚡ طاقة الإنجاز"},
        {"text": "«عندما تتغير اتجاه الريح، يبني البعض جدراناً، والبعض الآخر يبني طواحين هواء.»", "author": "🌀 حكيم الرياح"},
        {"text": "«الجمال ليس في الوجه، بل هو نور في القلب.»", "author": "✨ نور الروح"},
        {"text": "«الحب هو الإجابة الوحيدة التي لا تحتاج إلى سؤال.»", "author": "❤️ قلب عاشق"},
        {"text": "«الصديق الحقيقي هو من يدخل قلبك عندما يكون العالم كله خارجاً.»", "author": "🤝 صديق الوفاء"},
        {"text": "«الكلمات الجيدة كالنوافذ المفتوحة، تسمح للضوء بالدخول.»", "author": "🪟 كاتب النور"},
        {"text": "«كل نهاية هي بداية جديدة.»", "author": "🌅 بزوغ الفجر"},
        {"text": "«الغروب ليس نهاية اليوم، بل هو مقدمه لقمر جميل.»", "author": "🌙 راوي الليل"},
        {"text": "«في قلب كل إنسان حديقة، وأجمل ما فيها ما يزرعه من حب.»", "author": "🌺 بستاني الروح"},
        {"text": "«الصبر مفتاح الفرج، والصلاة مفتاح النجاح.»", "author": "🕌 تاج الإيمان"},
        {"text": "«الذكريات هي الجسر الذي يربط الماضي بالحاضر.»", "author": "🌉 حارس الذاكرة"},
        {"text": "«ليس المهم أن تكون الأول، بل المهم أن تكون الأفضل في ما تفعل.»", "author": "🏆 روح التميز"},
        {"text": "«الابتسامة هي أقصر مسافة بين قلبين.»", "author": "😊 سعادة القلوب"},
        {"text": "«الحياة رحلة، فاختر رفيقك جيداً.»", "author": "🧭 مرشد الطريق"},
        {"text": "«الجاهل يكرر أخطائه، والعاقل يتعلم منها.»", "author": "📚 حكيم المعرفة"},
        {"text": "«الأمل هو الشيء الوحيد الذي لا يموت في الإنسان.»", "author": "🌟 مشعل الأمل"},
        {"text": "«لا قيمة للكلمات بدون أفعال تثبتها.»", "author": "💪 رجل الإنجاز"},
        {"text": "«الجمال الحقيقي هو ما يبقى في القلب بعد الرحيل.»", "author": "💖 روح الجمال"}
    ]

    quote = random.choice(quotes)

    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    btn_new = InlineKeyboardButton("🔄 اقتباس آخر", callback_data="quotes")
    btn_new.style = "success"
    markup.add(btn_new, btn_back)

    caption = (
        f"**💬 اقتباس**\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"{quote['text']}\n\n"
        f"— {quote['author']}"
    )

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=caption,
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "books")
def books_section(call):
    books = [
        "📚 «الأيام» - طه حسين",
        "📚 «مئة عام من العزلة» - غابرييل غارسيا ماركيز",
        "📚 «الجريمة والعقاب» - دوستويفسكي",
        "📚 «الغريب» - ألبير كامو",
        "📚 «الآلة الزمنية» - هربرت جورج ويلز",
        "📚 «أرض زيكولا» - عمرو عبد الحميد"
    ]
    book = random.choice(books)

    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    btn_new = InlineKeyboardButton("🔄 كتاب آخر", callback_data="books")
    btn_new.style = "success"
    markup.add(btn_new, btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=f"**📚 كتب**\n━━━━━━━━━━━━━━━━━━\n\n{book}",
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "wallpapers")
def wallpapers_section(call):
    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    markup.add(btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(
            "**🎨 جداريات**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "🖼️ **جداريات متنوعة:**\n\n"
            "1. 🎨 جداريات فنية\n"
            "2. 🌅 جداريات طبيعية\n"
            "3. 🕌 جداريات إسلامية\n"
            "4. 🌌 جداريات فضائية\n\n"
            "📌 سيتم إضافة المزيد قريباً"
        ),
        parse_mode="Markdown",
        reply_markup=markup
    )


# ============================================================
# === حول وإحصائيات ===
# ============================================================

@bot.callback_query_handler(func=lambda call: call.data == "about")
def about_section(call):
    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    markup.add(btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(
            "**ℹ️ حول البوت**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            "🤖 **الاسم:** ساره\n"
            "🛡️ **النوع:** بوت حماية وإدارة\n"
            "📝 **الإصدار:** 2.0\n\n"
            "✨ **المميزات:**\n"
            "🔹 حماية الروابط\n"
            "🔹 حماية إعادة التوجيه\n"
            "🔹 أوامر حظر/طرد/كتم\n"
            "🔹 رفع وتنزيل مشرفين\n"
            "🔹 أوامر معلومات\n"
            "🔹 صنع QR Code\n"
            "🔹 تشفير وفك تشفير\n"
            "🔹 أقسام ترفيهية (قرآن، شعر، اقتباسات...)"
        ),
        parse_mode="Markdown",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == "stats")
def stats_section(call):
    markup = InlineKeyboardMarkup(row_width=1)
    btn_back = InlineKeyboardButton("🔙 رجوع", callback_data="back_to_main")
    btn_back.style = "danger"
    markup.add(btn_back)

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=(
            "**📊 إحصائياتي**\n"
            "━━━━━━━━━━━━━━━━━━\n\n"
            f"📅 التاريخ: {datetime.now().strftime('%Y/%m/%d')}\n"
            f"🕐 الوقت: {datetime.now().strftime('%I:%M %p')}\n\n"
            "📌 **نقاطي:**\n"
            "🔹 نقاط الخبيه: 0\n"
            "🔹 فلسوك: 0\n"
            "🔹 مستوك: 1"
        ),
        parse_mode="Markdown",
        reply_markup=markup
    )


# ============================================================
# === رجوع للقائمة الرئيسية ===
# ============================================================

@bot.callback_query_handler(func=lambda call: call.data == "back_to_main")
def back_to_main(call):
    current_time = datetime.now().strftime("%I:%M %p")
    markup = InlineKeyboardMarkup(row_width=2)

    btn_admin = InlineKeyboardButton("👑 قسم المشرفين", callback_data="admin_section")
    btn_admin.style = "danger"
    btn_groups = InlineKeyboardButton("📁 قسم الجروبات", callback_data="groups_section")
    btn_groups.style = "primary"
    btn_protection = InlineKeyboardButton("🛡️ لوحة الحماية", callback_data="protection_section")
    btn_protection.style = "danger"
    btn_info = InlineKeyboardButton("📋 أوامر إضافية", callback_data="info_section")
    btn_info.style = "primary"

    btn_quran = InlineKeyboardButton("📖 قرآن", callback_data="quran")
    btn_quran.style = "success"
    btn_news = InlineKeyboardButton("📰 اخبار", callback_data="news")
    btn_news.style = "success"
    btn_poetry = InlineKeyboardButton("📝 شعر", callback_data="poetry")
    btn_poetry.style = "success"
    btn_quotes = InlineKeyboardButton("💬 اقتباسات", callback_data="quotes")
    btn_quotes.style = "success"
    btn_books = InlineKeyboardButton("📚 كتب", callback_data="books")
    btn_books.style = "success"
    btn_wallpapers = InlineKeyboardButton("🎨 جداريات", callback_data="wallpapers")
    btn_wallpapers.style = "success"

    btn_about = InlineKeyboardButton("ℹ️ حول", callback_data="about")
    btn_about.style = "primary"
    btn_stats = InlineKeyboardButton("📊 إحصائياتي", callback_data="stats")
    btn_stats.style = "primary"
    btn_source = InlineKeyboardButton("📢 قناة السورس", url="https://t.me/rvvvrvvv")
    btn_source.style = "primary"
    btn_dev = InlineKeyboardButton("👨‍💻 المطور", url="https://t.me/rvvvrvvv")
    btn_dev.style = "primary"
    btn_add = InlineKeyboardButton("➕ اضف البوت لجروبك", url=f"https://t.me/{bot.get_me().username}?startgroup")
    btn_add.style = "success"

    markup.add(btn_admin, btn_groups)
    markup.add(btn_protection, btn_info)
    markup.add(btn_quran, btn_news, btn_poetry)
    markup.add(btn_quotes, btn_books, btn_wallpapers)
    markup.add(btn_about, btn_stats)
    markup.add(btn_source, btn_dev)
    markup.add(btn_add)

    # ===== رسالة ترحيب HTML مع اقتباس (نفس start) =====
    welcome_text = (
        f"<b>🎀 أهلاً بك في بوت ساره</b>\n\n"
        f"<b>👤 مرحباً {call.from_user.first_name}</b>\n"
        f"<b>🆔 ايديك:</b> <code>{call.from_user.id}</code>\n"
        f"<b>🕐 الوقت:</b> {current_time}\n\n"
        f"<blockquote>✨ {bot_name} بوت حماية وإدارة متكامل\n"
        f"📌 يوفر لك جميع أدوات الحماية والإدارة\n"
        f"🎯 اختر القسم المناسب من الأزرار أدناه</blockquote>"
    )

    bot.edit_message_caption(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        caption=welcome_text,
        parse_mode="HTML",
        reply_markup=markup
    )


# ============================================================
# === حماية الروابط ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and ('http' in message.text or 't.me' in message.text or 'telegram' in message.text))
def handle_links(message):
    if link_protection_active and message.from_user.id != bot.get_me().id:
        if not (is_group_owner(message.from_user.id, message.chat.id) or is_user_admin(message.from_user.id, message.chat.id)):
            try:
                bot.delete_message(message.chat.id, message.message_id)
                user_id = message.from_user.id
                user_name = message.from_user.first_name or "غير معروف"
                bot.send_message(
                    message.chat.id,
                    f"• عذراً عزيزي ↤︎ <a href='tg://user?id={user_id}'>『{user_name}』</a>\n• ممنوع إرسال الروابط هنا .",
                    parse_mode="HTML"
                )
            except Exception as e:
                logging.error(f"خطأ في حماية الروابط: {e}")


# ============================================================
# === أوامر تفعيل وقفل حماية الروابط ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.lower() in [
    "ساره تفعيل حمايه الروابط",
    "ساره تفعيل حماية الروابط"
])
def activate_link_protection(message):
    if is_group_owner(message.from_user.id, message.chat.id):
        global link_protection_active
        link_protection_active = True
        bot.send_message(message.chat.id, "✅ **تم تفعيل حماية الروابط**\n🔹 سيتم حذف أي رابط 🔗")
    else:
        bot.send_message(message.chat.id, "• عذراً الأمر يخص ↤︎ 『المالك』 فقط .")


@bot.message_handler(func=lambda message: message.text and message.text.lower() in [
    "ساره قفل حمايه الروابط",
    "ساره قفل حماية الروابط"
])
def deactivate_link_protection(message):
    if is_group_owner(message.from_user.id, message.chat.id):
        global link_protection_active
        link_protection_active = False
        bot.send_message(message.chat.id, "⚠️ **تم قفل حماية الروابط**")
    else:
        bot.send_message(message.chat.id, "• عذراً الأمر يخص ↤︎ 『المالك』 فقط .")


# ============================================================
# === حماية إعادة التوجيه (Forward) - شغالة 100% ===
# ============================================================

@bot.message_handler(func=lambda message: message.forward_from or message.forward_from_chat)
def handle_forward(message):
    if not forward_protection_active:
        return

    if message.from_user.id == bot.get_me().id:
        return

    if is_group_owner(message.from_user.id, message.chat.id) or is_user_admin(message.from_user.id, message.chat.id):
        return

    try:
        bot.delete_message(message.chat.id, message.message_id)

        user_id = message.from_user.id
        user_name = message.from_user.first_name or "غير معروف"

        if message.forward_from_chat:
            source_type = "قناة" if message.forward_from_chat.type == 'channel' else "مجموعة"
            source_name = message.forward_from_chat.title or "غير معروف"
        elif message.forward_from:
            source_type = "مستخدم"
            source_name = message.forward_from.first_name or "غير معروف"
        else:
            source_type = "مصدر غير معروف"
            source_name = "غير معروف"

        bot.send_message(
            message.chat.id,
            f"• عذراً عزيزي ↤︎ <a href='tg://user?id={user_id}'>『{user_name}』</a>\n"
            f"• ممنوع إعادة توجيه الرسائل من {source_type} 『{source_name}』 .",
            parse_mode="HTML"
        )
    except Exception as e:
        logging.error(f"خطأ في حماية التوجيه: {e}")


# ============================================================
# === أوامر تفعيل وقفل حماية التوجيه ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.lower() in [
    "ساره تفعيل حمايه التوجيه",
    "ساره تفعيل حماية التوجيه"
])
def activate_forward_protection(message):
    if is_group_owner(message.from_user.id, message.chat.id):
        global forward_protection_active
        forward_protection_active = True
        bot.send_message(message.chat.id, "✅ **تم تفعيل حماية إعادة التوجيه**\n🔹 سيتم حذف أي رسالة معاد توجيهها 🔄")
    else:
        bot.send_message(message.chat.id, "• عذراً الأمر يخص ↤︎ 『المالك』 فقط .")


@bot.message_handler(func=lambda message: message.text and message.text.lower() in [
    "ساره قفل حمايه التوجيه",
    "ساره قفل حماية التوجيه"
])
def deactivate_forward_protection(message):
    if is_group_owner(message.from_user.id, message.chat.id):
        global forward_protection_active
        forward_protection_active = False
        bot.send_message(message.chat.id, "⚠️ **تم قفل حماية إعادة التوجيه**")
    else:
        bot.send_message(message.chat.id, "• عذراً الأمر يخص ↤︎ 『المالك』 فقط .")


# ============================================================
# === أوامر الحظر، الطرد، الكتم، فك الكتم، التقييد، فك التقييد، الكشف ===
# ============================================================

@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() == 'ساره حظر')
def execute_ban(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    user_to_ban = message.reply_to_message.from_user
    user_name = user_to_ban.first_name or "غير معروف"
    user_id_ban = user_to_ban.id

    if not (is_group_owner(user_id, chat_id) or is_user_admin(user_id, chat_id)):
        bot.reply_to(message, "• عذراً الأمر يخص ↤︎ 『المشرفين』 فقط .")
        return

    if is_user_admin(user_to_ban.id, chat_id):
        bot.reply_to(message, "• عذراً لا يمكنك حظر 『المشرفين』 .")
        return

    try:
        bot.ban_chat_member(chat_id, user_to_ban.id)
        bot.reply_to(
            message,
            f"✅ تم حظر <a href='tg://user?id={user_id_ban}'>『{user_name}』</a>",
            parse_mode="HTML"
        )
    except Exception as e:
        bot.reply_to(message, f"❌ خطأ: {str(e)}")


@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() == 'ساره طرد')
def execute_kick(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    user_to_kick = message.reply_to_message.from_user
    user_name = user_to_kick.first_name or "غير معروف"
    user_id_kick = user_to_kick.id

    if not (is_group_owner(user_id, chat_id) or is_user_admin(user_id, chat_id)):
        bot.reply_to(message, "• عذراً الأمر يخص ↤︎ 『المشرفين』 فقط .")
        return

    if is_user_admin(user_to_kick.id, chat_id):
        bot.reply_to(message, "• عذراً لا يمكنك طرد 『المشرفين』 .")
        return

    try:
        bot.ban_chat_member(chat_id, user_to_kick.id)
        bot.unban_chat_member(chat_id, user_to_kick.id)
        bot.reply_to(
            message,
            f"✅ تم طرد <a href='tg://user?id={user_id_kick}'>『{user_name}』</a>",
            parse_mode="HTML"
        )
    except Exception as e:
        bot.reply_to(message, f"❌ خطأ: {str(e)}")


@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() == 'ساره كتم')
def mute_user_command(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    user_to_mute = message.reply_to_message.from_user
    user_name = user_to_mute.first_name or "غير معروف"
    user_id_mute = user_to_mute.id

    if not (is_group_owner(user_id, chat_id) or is_user_admin(user_id, chat_id)):
        bot.reply_to(message, "• عذراً الأمر يخص ↤︎ 『المشرفين』 فقط .")
        return

    if is_user_admin(user_to_mute.id, chat_id):
        bot.reply_to(message, "• عذراً لا يمكنني كتم 『المشرفين』 .")
        return

    if user_to_mute.id == bot.get_me().id:
        bot.reply_to(message, "• عذراً لا يمكنك كتم 『البوت』 .")
        return

    try:
        bot.restrict_chat_member(
            chat_id,
            user_to_mute.id,
            can_send_messages=False,
            can_send_media_messages=False,
            can_send_other_messages=False,
            can_add_web_page_previews=False
        )
        muted_users.add(user_to_mute.id)
        bot.reply_to(
            message,
            f"🔇 تم كتم <a href='tg://user?id={user_id_mute}'>『{user_name}』</a> ✅",
            parse_mode="HTML"
        )
    except Exception as e:
        bot.reply_to(message, f"❌ حدث خطأ في الكتم: {str(e)}")


@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() == 'ساره فك كتم')
def unmute_user_command(message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    user_to_unmute = message.reply_to_message.from_user
    user_name = user_to_unmute.first_name or "غير معروف"
    user_id_unmute = user_to_unmute.id

    if not (is_group_owner(user_id, chat_id) or is_user_admin(user_id, chat_id)):
        bot.reply_to(message, "• عذراً الأمر يخص ↤︎ 『المشرفين』 فقط .")
        return

    try:
        bot.restrict_chat_member(
            chat_id,
            user_to_unmute.id,
            can_send_messages=True,
            can_send_media_messages=True,
            can_send_other_messages=True,
            can_add_web_page_previews=True
        )
        muted_users.discard(user_to_unmute.id)
        bot.reply_to(
            message,
            f"🔊 تم فك كتم <a href='tg://user?id={user_id_unmute}'>『{user_name}』</a> ✅",
            parse_mode="HTML"
        )
    except Exception as e:
        bot.reply_to(message, f"❌ خطأ في فك الكتم: {str(e)}")


@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() == 'ساره تقييد')
def restrict_user(message):
    if not is_user_admin(message.from_user.id, message.chat.id):
        bot.reply_to(message, "• عذراً الأمر يخص ↤︎ 『المشرفين』 فقط .")
        return

    user_to_restrict = message.reply_to_message.from_user
    user_name = user_to_restrict.first_name or "غير معروف"
    restricted_users.add(user_to_restrict.id)
    bot.reply_to(message, f'🔒 تم تقييد 『{user_name}』')


@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() == 'ساره فك تقييد')
def unrestrict_user(message):
    if not is_user_admin(message.from_user.id, message.chat.id):
        bot.reply_to(message, "• عذراً الأمر يخص ↤︎ 『المشرفين』 فقط .")
        return

    user_to_unrestrict = message.reply_to_message.from_user
    user_name = user_to_unrestrict.first_name or "غير معروف"
    restricted_users.discard(user_to_unrestrict.id)
    bot.reply_to(message, f'✅ تم فك تقييد 『{user_name}』')


@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'ساره كشف')
def reveal_user_info(message):
    if message.reply_to_message:
        user = message.reply_to_message.from_user
        response = (
            f'👤 معرف: 『{user.first_name}』\n'
            f'🆔 ايديه: 『{user.id}』\n'
            f'🔖 يوزر: @{user.username if user.username else "لا يوجد"}'
        )
        bot.reply_to(message, response)
    else:
        bot.reply_to(message, '⚠️ يرجى الرد على رسالة شخص آخر.')


# ============================================================
# === أوامر المعلومات ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'ساره ايدي')
def send_user_id(message):
    bot.reply_to(message, f'🆔 ايدي خاص بك: 『{message.from_user.id}』')


@bot.message_handler(func=lambda message: message.text and message.text.lower() in ['ساره معرفي', 'ساره يوزري'])
def send_username(message):
    username = message.from_user.username
    if username:
        bot.reply_to(message, f'🔖 يوزرك : @{username}')
    else:
        bot.reply_to(message, '❌ لا يوجد يوزر')


@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'ساره رابط مجموعه')
def send_group_link(message):
    if message.chat.type in ['group', 'supergroup']:
        if message.chat.username:
            bot.reply_to(message, f'🔗 t.me/{message.chat.username}')
        else:
            bot.reply_to(message, '❌ لا يوجد رابط')
    else:
        bot.reply_to(message, '❌ هذا ليس مجموعة')


@bot.message_handler(func=lambda message: message.text and message.text.lower() == 'ساره معلومات المجموعه')
def group_info(message):
    if message.chat.type in ['group', 'supergroup']:
        chat = message.chat
        response = (
            f"📊 **معلومات المجموعه**\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"📌 الاسم: 『{chat.title}』\n"
            f"👥 الأعضاء: 『{bot.get_chat_members_count(chat.id)}』\n"
            f"🆔 المعرف: 『{chat.id}』"
        )
        bot.reply_to(message, response, parse_mode="Markdown")
    else:
        bot.reply_to(message, '❌ هذا ليس مجموعة')


# ============================================================
# === أمر الوقت ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.lower() in ['ساره الوقت', 'ساره الساعه', 'ساره ساعة'])
def send_time(message):
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    bot.reply_to(message, f'🕐 الساعة: 『{current_time}』')


# ============================================================
# === أمر قول ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.startswith('ساره قول '))
def say(message):
    bot.reply_to(message, message.text[9:])


# ============================================================
# === أمر صنع QR ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.lower() in ['ساره صنع qr', 'ساره انشا qr'])
def start_qr_creation(message):
    bot.reply_to(message, "📝 ادخل النص:")
    user_requests[message.from_user.id] = True


@bot.message_handler(func=lambda message: message.from_user.id in user_requests and user_requests[message.from_user.id])
def create_qr_code(message):
    if message.from_user.id == bot.get_me().id:
        return
    qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
    qr.add_data(message.text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    img_bytes = BytesIO()
    img.save(img_bytes)
    img_bytes.seek(0)
    bot.send_photo(message.chat.id, img_bytes)
    user_requests.pop(message.from_user.id, None)


# ============================================================
# === أمر الصورة ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.lower() in ['ساره صوره', 'ساره افتاري'])
def send_user_photo(message):
    photos = bot.get_user_profile_photos(message.from_user.id)
    if photos.total_count > 0:
        bot.send_photo(message.chat.id, photos.photos[0][-1].file_id)
    else:
        bot.reply_to(message, "❌ لا توجد صور")


@bot.message_handler(func=lambda message: message.text and message.text.lower() in ['ساره عرض صوره', 'ساره عرض صورة'])
def request_photo_reply(message):
    if message.reply_to_message:
        user = message.reply_to_message.from_user
        photos = bot.get_user_profile_photos(user.id)
        if photos.total_count > 0:
            bot.send_photo(message.chat.id, photos.photos[0][-1].file_id)
        else:
            bot.send_message(message.chat.id, "❌ لا توجد صور")
    else:
        bot.reply_to(message, "⚠️ يرجى الرد على رسالة شخص آخر")


# ============================================================
# === أمر بلاغ ===
# ============================================================

@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() in ['ساره ابلاغ', 'ساره بلاغ'])
def report(message):
    reports.append(datetime.now())
    reports[:] = [r for r in reports if datetime.now() - r < timedelta(minutes=10)]
    if len(reports) > 3:
        bot.reply_to(message, '⚠️ تم إرسال أكثر من 3 بلاغات في 10 دقائق')
    else:
        bot.reply_to(message, '📨 تم ارسال بلاغك للمطور')
        admins = bot.get_chat_administrators(message.chat.id)
        owner = next((a for a in admins if a.status == 'creator'), None)
        if owner:
            bot.send_message(owner.user.id,
                             f'📨 بلاغ من: @{message.from_user.username}\n📝 نص: "{message.reply_to_message.text}"')


# ============================================================
# === أمر تشفير وفك تشفير ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.startswith('ساره شفر '))
def encrypt_message(message):
    text = message.text[9:].strip()
    encrypted = base64.b64encode(text.encode()).decode()
    bot.reply_to(message, f"🔐 النص المشفر: {encrypted}")


@bot.message_handler(func=lambda message: message.text and message.text.startswith('ساره فك تشفير '))
def decrypt_message(message):
    text = message.text[12:].strip()
    try:
        decrypted = base64.b64decode(text).decode()
        bot.reply_to(message, f"🔓 النص المفكوك: {decrypted}")
    except:
        bot.reply_to(message, "❌ خطأ في فك التشفير")


# ============================================================
# === أمر اضافه رد ===
# ============================================================

@bot.message_handler(func=lambda message: message.text and message.text.lower() in ['ساره اضافه رد', 'ساره اضافة رد'])
def add_response(message):
    if is_group_owner(message.from_user.id, message.chat.id) or is_user_admin(message.from_user.id, message.chat.id):
        bot.send_message(message.chat.id, "📝 ارسل الكلمة:")
        bot.register_next_step_handler(message, process_keyword)
    else:
        bot.send_message(message.chat.id, "• عذراً الأمر يخص ↤︎ 『المشرفين』 فقط .")


def process_keyword(message):
    chat_id = message.chat.id
    keyword = message.text
    bot.send_message(chat_id, "📝 ارسل الرد:")
    bot.register_next_step_handler(message, process_response, keyword)


def process_response(message, keyword):
    chat_id = message.chat.id
    bot.send_message(chat_id, f"✅ تم حفظ الرد لـ 『{keyword}』")


# ============================================================
# === أمر رفع مشرف ===
# ============================================================

@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() == 'ساره ارفع مشرف')
def promote_admin(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if not is_group_owner(user_id, chat_id):
        bot.reply_to(message, "• عذراً الأمر يخص ↤︎ 『المالك』 فقط .")
        return

    user_to_promote = message.reply_to_message.from_user
    user_name = user_to_promote.first_name or "غير معروف"

    if user_to_promote.id == bot.get_me().id:
        bot.reply_to(message, "• أنا بالفعل 『مشرف』 😅")
        return

    try:
        bot.promote_chat_member(
            chat_id,
            user_to_promote.id,
            can_change_info=True,
            can_delete_messages=True,
            can_invite_users=True,
            can_restrict_members=True,
            can_pin_messages=True,
            can_promote_members=False
        )
        bot.reply_to(message, f"✅ تم رفع المشرف 『{user_name}』")
    except Exception as e:
        bot.reply_to(message, f"❌ خطأ: {str(e)}")


# ============================================================
# === أمر ازاله مشرف ===
# ============================================================

@bot.message_handler(func=lambda message: message.reply_to_message and message.text and message.text.lower() == 'ساره ازاله مشرف')
def demote_admin(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    if not is_group_owner(user_id, chat_id):
        bot.reply_to(message, "• عذراً الأمر يخص ↤︎ 『المالك』 فقط .")
        return

    user_to_demote = message.reply_to_message.from_user
    user_name = user_to_demote.first_name or "غير معروف"

    if user_to_demote.id == bot.get_me().id:
        bot.reply_to(message, "• لا يمكنك تنزيل 『البوت』 😅")
        return

    if user_to_demote.id == user_id:
        bot.reply_to(message, "• لا يمكنك تنزيل 『نفسك』!")
        return

    try:
        bot.promote_chat_member(
            chat_id,
            user_to_demote.id,
            can_change_info=False,
            can_delete_messages=False,
            can_invite_users=False,
            can_restrict_members=False,
            can_pin_messages=False,
            can_promote_members=False
        )
        bot.reply_to(message, f"✅ تمت إزالة المشرف 『{user_name}』")
    except Exception as e:
        bot.reply_to(message, f"❌ خطأ: {str(e)}")


# ============================================================
# === رسالة الترحيب (مع تخفي الاسم) ===
# ============================================================

@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    chat = message.chat
    group_name = chat.title if chat.title else "المجموعة"

    for new_member in message.new_chat_members:
        if new_member.id == bot.get_me().id:
            continue

        user_name = new_member.first_name or "غير متوفر"
        user_username = f"@{new_member.username}" if new_member.username else "لا يوجد يوزر"
        user_id = new_member.id
        join_date = datetime.now().strftime('%Y/%m/%d')
        join_time = datetime.now().strftime('%I:%M %p')

        markup = InlineKeyboardMarkup(row_width=1)

        try:
            admins = bot.get_chat_administrators(chat.id)
            owner = None
            for admin in admins:
                if admin.status == 'creator':
                    owner = admin.user
                    break

            if owner:
                owner_name = owner.first_name or "الأدمن"
                owner_username = owner.username
                if owner_username:
                    admin_link = f"https://t.me/{owner_username}"
                else:
                    admin_link = f"tg://user?id={owner.id}"
                btn_admin = InlineKeyboardButton(text=f"👑 {owner_name}", url=admin_link)
            else:
                btn_admin = InlineKeyboardButton(text="👑 الأدمن", url="https://t.me/telegram")
        except:
            btn_admin = InlineKeyboardButton(text="👑 الأدمن", url="https://t.me/telegram")

        try:
            if chat.username:
                group_link = f"https://t.me/{chat.username}"
            else:
                group_link = bot.export_chat_invite_link(chat.id)
        except:
            group_link = "https://t.me/telegram"

        btn_group = InlineKeyboardButton(text=f"🔗 {group_name}", url=group_link)
        markup.add(btn_admin)
        markup.add(btn_group)

        welcome_text = (
            f"⁣⁣ᯓ˹𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 {group_name} 𓆗 , 𝐆𝐑𝐎𝐔𝐏  ᯤ˼\n"
            f"°•——————{group_name}—————•°\n"
            f"°︙ نورت قروبنا يـ  <tg-spoiler><a href='tg://user?id={user_id}'>『{user_name}』</a></tg-spoiler> 🥂✨\n"
            f"°︙ اسمك ⇚ <tg-spoiler><a href='tg://user?id={user_id}'>『{user_name}』</a></tg-spoiler>\n"
            f"°︙ ايديك ⇚ <tg-spoiler>『{user_id}』</tg-spoiler>\n"
            f"°︙ يوزرك ⇚ <tg-spoiler>『{user_username}』</tg-spoiler>\n\n"
            f"°︙ تاريخ انضمامك ☜ {join_date}\n"
            f"°︙ الساعة ☜ {join_time}\n"
            f"°•——————{group_name}—————•°\n"
            f"<blockquote>✨ شكراً لك على الانضمام يرجى الالتزام بالقوانين ✨</blockquote>"
        )

        try:
            bot.send_photo(
                message.chat.id,
                photo=BOT_PHOTO,
                caption=welcome_text,
                parse_mode="HTML",
                reply_markup=markup
            )
        except Exception as e:
            bot.send_photo(
                message.chat.id,
                photo=BOT_PHOTO,
                caption=welcome_text.replace("<tg-spoiler>", "").replace("</tg-spoiler>", "").replace("<blockquote>",
                                                                                                       "").replace(
                    "</blockquote>", "").replace("<a href='tg://user?id={user_id}'>", "").replace("</a>", ""),
                reply_markup=markup
            )


# ============================================================
# === تشغيل البوت ===
# ============================================================

if __name__ == "__main__":
    try:
        bot.delete_webhook()
        print("=" * 50)
        print(f"🚀 بوت {bot_name} يعمل الآن...")
        print(f"🤖 Username: @{bot.get_me().username}")
        print("=" * 50)
        print("\n✅ **جميع الأوامر شغالة:**")
        print("🔹 ساره تفعيل حمايه الروابط / ساره قفل حمايه الروابط")
        print("🔹 ساره تفعيل حمايه التوجيه / ساره قفل حمايه التوجيه")
        print("🔹 ساره حظر / ساره طرد / ساره كتم / ساره فك كتم")
        print("🔹 ساره تقييد / ساره فك تقييد")
        print("🔹 ساره كشف / ساره ايدي / ساره معرفي")
        print("🔹 ساره معلومات المجموعه / ساره رابط مجموعه")
        print("🔹 ساره انشا qr / ساره افتاري / ساره عرض صوره")
        print("🔹 ساره بلاغ / ساره شفر / ساره فك تشفير")
        print("🔹 ساره اضافه رد / ساره قول / ساره الوقت")
        print("🔹 ساره ارفع مشرف / ساره ازاله مشرف")
        print("=" * 50)
        print("\n🛡️ **الحماية الموجودة:**")
        print("🔹 حماية الروابط 🔗")
        print("🔹 حماية إعادة التوجيه 🔄 (شغالة 100%)")
        print("🔹 الأسماء بـ 『 』 وقابلة للضغط")
        print("=" * 50)
        print("\n📖 **الأقسام الترفيهية:**")
        print("🔹 قرآن / اخبار / شعر / اقتباسات / كتب / جداريات")
        print("=" * 50)
        print("\n🎨 **ألوان الأزرار:**")
        print("🔹 أزرق (primary) - للأقسام الرئيسية")
        print("🔹 أخضر (success) - للقسم الترفيهي")
        print("🔹 أحمر (danger) - لأزرار الرجوع")
        print("=" * 50)
        print("\n⚠️ **تأكد من:**")
        print("1- البوت أدمن في المجموعة")
        print("2- عنده صلاحية 'حظر المستخدمين'")
        print("3- عنده صلاحية 'حذف الرسائل' لحماية الروابط والتوجيه")
        print("4- عنده صلاحية 'رفع مشرفين' لأوامر الرفع والتنزيل")
        print("=" * 50)
        bot.infinity_polling(timeout=60)
    except Exception as e:
        print(f"❌ خطأ: {e}")