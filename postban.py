import asyncio
import re
import datetime
import redis
import hashlib
from collections import defaultdict
from pyrogram import Client, idle, filters
from pyrogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto, InputMediaVideo
from pyrogram.enums import MessageEntityType, ChatType
from pyrogram.errors import ChatWriteForbidden


answers = {
    "start": """👋 به دستیار محتوا، ربات هوشمند نشر خودکار محتوا خوش آمدید.

 با استفاده از این ربات، می‌توانید کانال‌ها یا گروه‌های خود را ثبت کرده و سپس منبع‌هایی مانند کانال‌های خبری، آموزشی یا تبلیغاتی را به آن‌ها متصل نمایید.

📲 ربات به‌صورت خودکار پیام‌های ارسال‌شده در منبع‌ها را دریافت کرده، در صورت نیاز بازنویسی و بهینه‌سازی می‌کند و سپس آن‌ها را در کانال یا گروه شما منتشر می‌کند.

🎯 شما می‌توانید:

👈 مشخص کنید چه نوع پیام‌هایی (متن، عکس، ویدیو و...) مجاز هستند
👈 محتوای پیام‌ها را تغییر دهید (رسمی‌تر، محاوره‌ای‌تر، همراه با ایموجی و...)
👈 محتوای پیام هارا بطور خودکار به زبان دیگری ترجمه کنید
👈 از پیام‌های تکراری یا تبلیغاتی جلوگیری کنید

🔸 برای شروع، لطفاً ابتدا یکی از کانال‌ها یا گروه‌های خود را اضافه نمایید.""",

    "help": """📘 راهنمای استفاده از ربات دستیار محتوا

به ربات دستیار محتوا خوش آمدید 🌟
دستیار محتوا یک ابزار هوشمند برای نشر خودکار و بهبود‌یافته‌ی محتوا از کانال‌های منبع به کانال‌ها یا گروه‌های شماست. با کمک این ربات می‌توانید مدیریت انتشار محتوا را حرفه‌ای‌تر، ساده‌تر و سریع‌تر انجام دهید.

🔹 ربات برای چه کسانی مناسب است؟
دستیار محتوا انتخاب مناسبی است اگر:

1. می‌خواهید به‌صورت خودکار محتوای متنوع و مرتبط را از منابع دلخواه در کانال یا گروه خود منتشر کنید
2. به دنبال ویرایش و بهینه‌سازی متن پیام‌ها هستید
3. می‌خواهید کانال یا گروه خود را با محتوای تازه، خواندنی و متفاوت نسبت به منبع، به‌روز نگه دارید
4. به یک راهکار خودکار و هوشمند برای مدیریت نشر محتوا نیاز دارید

🔧 ربات چطور کار می‌کند؟
1. افزودن کانال/گروه مقصد:
ابتدا کانال یا گروهی که می‌خواهید محتوا به آن ارسال شود را به ربات معرفی می‌کنید.

2. افزودن کانال منبع:
سپس کانالی که می‌خواهید از آن پیام‌ها منتقل شود را به عنوان «منبع» به ربات معرفی می‌کنید.

3. تنظیمات دلخواه:
می‌توانید تنظیم کنید چه نوع پیام‌هایی ارسال شوند، محتواها تغییر کنند، رسمی‌تر یا محاوره‌ای‌تر شوند، ایموجی اضافه شود و... ✨
""",

    "rules": """📜 قوانین و مقررات استفاده از ربات دستیار محتوا

لطفاً پیش از استفاده از ربات، این قوانین را به دقت مطالعه فرمایید. استفاده از ربات به منزله‌ی پذیرش کامل این موارد است:

ثبت یا اتصال کانال‌ها و گروه‌هایی با محتوای غیرقانونی، از جمله موارد زیر، به‌شدت ممنوع بوده و منجر به مسدودسازی دائمی دسترسی خواهد شد:

1.  فروش یا تبلیغ اسلحه، مواد مخدر، مشروبات الکلی یا موارد مشابه
2.  محتوای مستهجن یا خلاف عفت عمومی
3.  قمار، شرط‌بندی یا هرگونه فعالیت مالی غیرمجاز
4.  تبلیغات فریبنده، هرمی یا کلاهبرداری
5.  مسئولیت کامل محتواهای منتشر شده در کانال‌ها و گروه‌های متصل به ربات بر عهده مالک آن‌هاست.

در صورت مشاهده تخلف، تیم پشتیبانی ربات حق دارد بدون اطلاع قبلی دسترسی کاربر را مسدود نماید.

💡 در صورتی که اشتراک شما از نوع رایگان باشد، ممکن است تبلیغات مرتبط با ربات در پیام‌های ارسالی نمایش داده شود. برای حذف تبلیغات و بهره‌مندی از امکانات بیشتر، می‌توانید اشتراک حرفه‌ای تهیه نمایید.

✅ استفاده شما از این سرویس، به منزله پذیرش کامل این قوانین است. قوانین ممکن است در آینده بروزرسانی شوند.""",

    "support": "پیام خود را در قالب یک پیام ارسال کنید !",
    "support_sent": "پیام شما برای پشتیبانی ارسال شد !",
    "back_to_main": "به منوی اصلی برگشتید !",
    "add_channel": """🔸لطفاً آیدی کانال یا گروه خود را با علامت @ ارسال کنید.
به‌عنوان نمونه:
@test

⚠️ توجه: برای اینکه ربات بتواند در کانال یا گروه شما پست ارسال کند، لازم است که به عنوان ادمین در آن اضافه شده باشد.""",

    "add_channel_failed": """❌ لطفاً اطمینان حاصل کنید که ربات را به کانال یا گروه موردنظر اضافه کرده‌اید و دسترسی ادمین به آن داده‌اید. سپس دوباره تلاش کنید.

🤳 درصورتی که نیاز به راهنمایی دارید، با پشتیبانی در ارتباط باشید !""",

    "add_channel_success": """✅ کانال «test» با موفقیت به لیست کانال ‌های شما اضافه شد.

🔸 اکنون می‌توانید کانال‌ها یا گروه‌هایی را به عنوان منبع ثبت کنید تا پیام‌های آن‌ها به‌صورت خودکار در این کانال منتشر شوند.""",

    "add_channel_duplicate": "⭕️ این کانال یا گروه قبلاً ثبت شده است !",
    "channels": """🔸 کانال / گروه های ثبت شده توسط شما به شرح زیر است:

جهت مدیریت هرکدام، به روی آن کلیک کنید.""",
    "channels_none": "لیست کانال های شما خالی است !",
    "account": """👤 حساب شما:

📣 تعداد کانال / گروه ها: channels
📁 تعداد منبع های متصل شده: sources

📩 کل پست های ارسال شده: posts

📩 پست های ارسال شده امروز: today_posts
✍️ تعداد پست های باقیمانده مجاز روز: free_today_posts

💠 اشتراک فعلی شما:

                🔰     بسته plan_name     🔰

📣 حداکثر تعداد کانال / گروه ها: max_channels
📁 حداکثر تعداد منبع ها: max_sources
📨 تعداد کل پست ها: max_posts
📨 تعداد پست های روزانه: max_daily_posts
🛡 جلوگیری از نمایش تبلیغات: anti_ads
📇 امکان تایید پست ها: confirm_posts""",

    "buy_subscription": """                🔰     بسته plan_name     🔰

📣 حداکثر تعداد کانال / گروه ها: max_channels
📁 حداکثر تعداد منبع ها: max_sources
📨 تعداد کل پست ها: max_posts
📨 تعداد پست های روزانه: max_daily_posts
🛡 جلوگیری از نمایش تبلیغات: anti_ads
📇 امکان تایید پست ها: confirm_posts

💳 قیمت: price تومان
""",

    "participation_sales": """🔰 به بخش مشارکت در فروش خوش آمدید.

💵 شما با دعوت از دوستان خود در ربات میتوانید 30 درصد از خرید آن هارا به موجودی خود اضافه کرده و در خرید از اشتراک ها به عنوان تخفیف استفاده کنید.

🔸 افراد دعوت شده توسط شما: invite_count نفر
🔸 موجودی حال حاضر شما: wallet تومان""",

    "invite_banner": """*دوست داری محتوای کانالت همیشه تازه، حرفه‌ای و متفاوت باشه؟*
دیگه نگران جمع‌آوری محتوا، بازنویسی یا انتشار دستی نباش...

📡 دستیار محتوا، ربات هوشمند نشر محتوای خودکار، به کمکت میاد!

فقط کانال های منبع موردنظرت رو اضافه کن،
دستیار محتوا به‌طور خودکار محتوای اون‌ها رو دریافت می‌کنه،
 بازنویسی و بهینه‌شون می‌کنه،
و در کانال یا گروهت منتشر می‌کنه — بدون دردسر، بدون تکرار!

🔸 مناسب برای مدیران حرفه‌ای، خبرگزاری‌ها، فروشگاه‌ها و تمام کسانی که به نظم و کیفیت اهمیت میدن.

📲 همین حالا شروع کن و کانالت رو هوشمند بساز:

link
""",

    "open_channel": """🔸 کانال channel_name انتخاب شد

❔ وضعیت کانال: status
📁 منبع های متصل شده: sources

📩 کل پست های ارسال شده به کانال: posts
📩 پست های ارسال شده امروز: today_posts""",

    "channel_deleted": "کانال test پاک شد !",
    "add_source": "لطفاً آیدی کانال منبعی که می‌خواهید پیام‌های آن به کانال شما ارسال شود را وارد کنید.",
    "add_source_failed": """❌ منبع ارسالی یافت نشد، اطمینان حاصل کنید که آیدی کانال مدنظر صحیح است.

درصورتی که دچار مشکل هستید میتوانید با پشتیبانی در ارتباط باشید 👇""",

    "add_source_success": """✅ کانال «source» با members عضو به عنوان کانال منبع برای کانال «test» اضافه شد.
🔸 از این پس، پیام‌های ارسال شده از کانال «source»، با تغییرات تعیین شده، به کانال «test» نیز ارسال خواهند شد.

👈 درصورت تمایل به اضافه کردن منبع جدید، آیدی کانال منبع جدید را ارسال کنید، در غیراینصورت دکمه برگشت را بفرشارید.""",

    "add_source_duplicate": "این منبع قبلا به این کانال اضافه شده است.",
    "source_is_empty": "لیست منبع خالی می باشد !",
    "source_list": "🔸 منبع های متصل شده به کانال channel به شرح زیر است:",
    "words_anti_ads": "🔸 در این بخش می‌توانید مشخص کنید که برخی کلمات یا جملات موجود در پیام‌ها، به ‌صورت خودکار تبلیغات شناسایی شوند.",
    "add_anti_ads_words": "کلمه یا جمله را وارد کنید.",
    "source_info": """🔸 منبع source برای کانال channel انتخاب شد.

📩 کل پست های ارسال شده از این منبع: all_posts
📩 پست های ارسال شده از این منبع در روز جاری: today_posts""",

    "content_settings": """⚙️ به تنظیمات کانال «channel» خوش آمدید.

🔸 در این بخش می‌توانید تنظیمات مختلفی را برای این کانال مدیریت کنید؛ از جمله:

🔰 تغییر نحوه انتشار پست‌ها
🔰 کنترل نوع پیام‌های مجاز
🔰 و ...""",

    "hide_source_message": """🔸 درصورت فعال بودن این گزینه، آیدی و نام کانال شما جایگزین آیدی و نام کانال منبع در پست ها میشود، مثال:

به کانال فلان بپیوندید => به کانال channel بپیوندید.

📍 وضعیت فعلی: status""",
    "paste_username": """🔸 درصورت فعال بودن این گزینه، آیدی کانال شما به انتهای پست ها چسبانده میشود.

📍 وضعیت فعلی: status""",
    "confirm_posts": """🔸 در صورت فعال بودن این گزینه، هر پست قبل از انتشار در کانال شما، ابتدا برای تأیید به شما ارسال می‌شود.
👈 تنها پس از تأیید شما، پست به‌صورت نهایی در کانال منتشر خواهد شد.

📍 وضعیت فعلی: status""",
    "anti_ads": """🔸 درصورت فعال بودن این گزینه، پست ها بررسی میشوند و درصورتی تبلیغاتی بودن، از شما تاییدیه بابت ارسال آن در کانال شما گرفته میشود.

📍 وضعیت فعلی: status""",
    "allowed_posts": """🔸 در این بخش می‌توانید تعیین کنید که ربات اجازه ارسال چه نوع پیام‌هایی از منابع در کانال «channel» را دارد.
⚠️ نکته: به‌طور پیش‌فرض، تمامی پست‌ها مجاز هستند. برای تغییر وضعیت هر نوع پست (مجاز یا غیرمجاز)، کافی است بر روی آن کلیک کنید.""",
    "paste_text": """🔸 در این بخش میتوانید متنی اضافه کنید تا به انتهای پست هایی که قرار است در کانال channel ارسال شود چسبانده شود.

✍️ متن فعلی: status""",
    "placement_text": """🔸 در این بخش می‌توانید مشخص کنید که برخی کلمات یا جملات موجود در پیام‌ها، به‌صورت خودکار با عبارت‌های دلخواه شما جایگزین شوند.

👈 برای مثال: میتوانید تعیین کنید جمله «به کانال channel خوش آمدید» با جمله «به کانال پست بان خوش آمدید» در پست ها جایگزین شود.""",

    "delete_paste_text": "متن حذف شد !",
    "paste_text_saved": "متن ذخیره شد !",
    "change_paste_text": "✍️ متنی که میخواهید به انتهای پست ها در کانال channel چسبانده شود را ارسال کنید !",
    "add_placement_text_key": "🔸 جمله یا کلمه ای که میخواهید از متن پیام حذف شده و کلمه یا جمله مدنظر شما با آن جایگزین شود را ارسال کنید:",
    "add_placement_text_value": "🔸 حال جمله یا کلمه ای که میخواهید با «key» جایگزین شود را ارسال کنید:",
    "add_placement_text_saved": "✅ جایگزاری مدنظر ثبت شد، «key» در پست ها با «value» جایگزین خواهد شد.",
    "action_placement_text": "🔸 در این جایگزاری، عبارت [key] از متن پست ها حذف شده و عبارت [value] با آن جایگزین میشود.",
    "limit_error": """شما در حال استفاده از اشتراک «plan» هستید که به شما امکان ثبت counter action را می‌دهد.
در صورتی که نیاز به اضافه کردن action بیشتر دارید، می‌توانید با خرید اشتراک ارتقاء یافته، این عدد را افزایش دهید .""",

    "card_number": """مبلغ price تومان به کارت زیر واریز نماید 👇

card

🖼 پس از پرداخت عکس رسید خود را به پشتیبانی ارسال کنید.""",

    "access_denied": "پلن شما از این قابلیت پشتیبانی نمی کند ❌"
}

plans = {
    "free": {
        "name": "رایگان",
        "max_channels": 2,
        "max_sources": 2,
        "max_posts": 100,
        "max_daily_posts": 100,
        "anti_ads": False,
        "confirm_posts": True,
        "price": "0"
    },
    "bronze": {
        "name": "برونزی",
        "max_channels": 3,
        "max_sources": 3,
        "max_posts": 3000,
        "max_daily_posts": 200,
        "anti_ads": True,
        "confirm_posts": True,
        "price": "80.000"
    },
    "silver": {
        "name": "نقره ای",
        "max_channels": 4,
        "max_sources": 4,
        "max_posts": 9000,
        "max_daily_posts": 400,
        "anti_ads": True,
        "confirm_posts": True,
        "price": "200.000"
    },
    "gold": {
        "name": "طلایی",
        "max_channels": 10,
        "max_sources": 10,
        "max_posts": 18000,
        "max_daily_posts": 700,
        "anti_ads": True,
        "confirm_posts": True,
        "price": "500.000"
    },
    "gold_plus": {
        "name": "طلایی پلاس",
        "max_channels": 20,
        "max_sources": 20,
        "max_posts": 75000,
        "max_daily_posts": 4000,
        "anti_ads": True,
        "confirm_posts": True,
        "price": "2.200.000"
    }
}

admins = [5844189101, 416340608]
redis = redis.StrictRedis(host='localhost', port=6379, db=0, decode_responses=True)
red, green, yellow, purple, default = '\033[31m', '\033[32m', '\033[33m', '\033[35m', '\033[0m'

bot_id = ""
helper_id = ""
bot_username = ""
album_buffers = defaultdict(list)
album_tasks = {}
hash_callback_data = {}

app = Client(
    'Mohsen Mesi-PostBan',
    api_id=29908753,
    api_hash="23ffe2bf7b62fc987245ab92df84f6d3",
    bot_token='8268262998:AAElJ2c78j-JMU97ziL9irxBIMXqB8UO_E0',
    lang_code='en'
)
helper = Client(
    'Mohsen Mesi-Helper',
    api_id=29908753,
    api_hash="23ffe2bf7b62fc987245ab92df84f6d3",
    device_model="samsungSM-M045F",
    system_version="SDK 26",
    app_version="mhsFC fouoWS17 921.451931zA",
    lang_code='en'
)


async def redis_set_value(key, value, ex=None):
    redis.set(f"Mohsen-PostBan-{key}", value, ex=ex)


async def redis_get_value(key):
    value = redis.get(f"Mohsen-PostBan-{key}")
    return value


async def redis_is_on(key):
    value = redis.get(f"Mohsen-PostBan-{key}")
    if value == "on":
        return True

    return False


async def admin_commands(message):
    if message.text == "➡️ برگشت":
        await redis_set_value("Admin-CardNumberAction", "off")
        await redis_set_value("Admin-ChangeUserPlanAction", "off")
        await redis_set_value("AddForceJoinAction", "off")
        await message.reply("به منوی اصلی بازگشتید !", reply_markup=keyboard_buttons("admin_start"))

    elif await redis_is_on("AddForceJoinAction"):
        if message.text.startswith(("@", "-")):
            channel = message.text.split("\n")[0]
            url = message.text.split("\n")[1]
            redis.sadd("Mohsen-PostBan-ForceJoinChannels", channel)
            redis.hset("Mohsen-PostBan-ForceJoinButtons", channel, url)
            await redis_set_value("AddForceJoinAction", "off")
            await message.reply("کانال ذخیره شد ✅", reply_markup=keyboard_buttons("admin_start"))
        else:
            await message.reply("فرمت ارسال شده اشتباه است ❌", reply_markup=keyboard_buttons("back_to_main"))

    elif await redis_is_on("Admin-CardNumberAction"):
        await redis_set_value("Admin-CardNumber", message.text)
        await redis_set_value("Admin-CardNumberAction", "off")
        await message.reply("شماره کارت ذخیره شد ✅", reply_markup=keyboard_buttons("admin_start"))

    elif await redis_is_on("Admin-ChangeUserPlanAction"):
        if redis.sismember("Mohsen-PostBan-AllUsers", message.text):
            await redis_set_value("Admin-ChangeUserPlanAction", "off")
            await message.reply("اطلاعات کاربر با موفقیت گرفته شد ✅", reply_markup=keyboard_buttons("admin_start"))
            await message.reply(f"پلن کاربر {message.text} به شرح زیر است 👇", reply_markup=inline_buttons("user_plan", chat_id=message.text))
        else:
            await message.reply("کاربر مورد نظر یافت نشد ❌", reply_markup=keyboard_buttons("back_to_main"))

    elif message.text == "/start":
        await message.reply("به پنل کاربری خوش آمدید !", reply_markup=keyboard_buttons("admin_start"))

    elif message.text == "📊 آمار ربات":
        all_users = redis.smembers("Mohsen-PostBan-AllUsers")
        all_channels = 0
        all_sources = 0
        all_posts = 0
        today_posts = 0
        for user in all_users:
            all_channels += redis.scard(f"Mohsen-PostBan-Channels-{user}")
            all_sources += await get_len_sources(user)
            all_posts += redis.llen(f"Mohsen-PostBan-AllPosts-{user}")
            today_posts += redis.llen(f"Mohsen-PostBan-AllPosts-{user}-{datetime.datetime.now().strftime('%Y-%m-%d')}")

        info = f"📊 تعداد کل کاربر ها : {len(all_users)}" + "\n" + f"تعداد کل کانال ها : {all_channels}" + "\n" + f"تعداد کل منبع ها : {all_sources}" \
              + "\n" + f"تعداد کل پست ها : {all_posts}" + "\n" + f"تعداد کل پست های امروز : {today_posts}"

        await message.reply(info)

    elif message.text == "💳 افزودن شماره کارت":
        await redis_set_value("Admin-CardNumberAction", "on")
        await message.reply("شماره کارت خود را ارسال کنید !", reply_markup=keyboard_buttons("back_to_main"))

    elif message.text == "🕹 تغییر پلن کاربر":
        await redis_set_value("Admin-ChangeUserPlanAction", "on")
        await message.reply("چت آیدی کاربر را ارسال کنید !", reply_markup=keyboard_buttons("back_to_main"))

    elif message.text == "⚙️ تنظیمات جوین اجباری":
        await message.reply("⚙️ تنظیمات جوین اجباری به شرح زیر است !", reply_markup=inline_buttons("admin_force_join"))

    elif message.reply_to_message:
        message_info = redis.hget("Mohsen-PostBan-SenderMessages", message.reply_to_message.id)
        if message_info:
            user_id = message_info.split("*")[0]
            message_id = message_info.split("*")[1]
            await app.copy_message(user_id, message.chat.id, message.id, reply_to_message_id=int(message_id))
            await message.reply("پیام شما با موفقیت ارسال شد ✅")


async def user_commands(message):
    chat_id = message.chat.id

    if not await check_force_join(chat_id):
        return await force_join_message(chat_id)

    if message.text == "➡️ برگشت":
        await message.reply(answers["back_to_main"], reply_markup=keyboard_buttons("start"))
        await redis_set_value(f"SendMessageToSupport-{chat_id}", "off")
        await redis_set_value(f"AddChannel-{chat_id}", "off")
        await redis_set_value(f"AddSource-{chat_id}", "off")
        redis.delete(f"Mohsen-PostBan-AddPasteText-{chat_id}")
        redis.delete(f"Mohsen-PostBan-AddPlacementText-{chat_id}")
        redis.delete(f"Mohsen-PostBan-PlacementTextKey-{chat_id}")
        redis.delete(f"Mohsen-PostBan-AddAntiAdsWords-{chat_id}")

    elif await redis_is_on(f"AddChannel-{chat_id}"):
        if await check_channel(message.text, chat_id):
            channel = await app.get_chat(message.text)
            if redis.sismember(f"Mohsen-PostBan-Channels-{chat_id}", channel.id):
                await message.reply(answers["add_channel_duplicate"])
            else:
                redis.sadd(f"Mohsen-PostBan-Channels-{chat_id}", channel.id)
                redis.hset(f"Mohsen-PostBan-ChannelInfo", channel.id, channel.title)
                redis.hset(f"Mohsen-PostBan-ChannelOwner", channel.id, chat_id)
                redis.hset(f"Mohsen-PostBan-ChannelUsername", channel.id, f"@{channel.username}")
                await redis_set_value(f"Status-{chat_id}-{channel.id}", "on")
                await message.reply(answers["add_channel_success"].replace("test", channel.title), reply_markup=keyboard_buttons("start"))
                await redis_set_value(f"AddChannel-{chat_id}", "off")
        else:
            await message.reply(answers["add_channel_failed"], reply_markup=keyboard_buttons("back_to_main"))

    elif await redis_is_on(f"AddSource-{chat_id}"):
        if not await check_limit(chat_id, "add_source"):
            return

        channel = await check_source(message.text)
        channel_id = await redis_get_value(f"TempChannel-{chat_id}")
        if channel is False:
            await message.reply(answers["add_source_failed"], reply_markup=keyboard_buttons("back_to_main"))

        elif redis.sismember(f"Mohsen-PostBan-Sources-{chat_id}-{channel_id}", channel.id):
            await message.reply(answers["add_source_duplicate"], reply_markup=keyboard_buttons("back_to_main"))

        else:
            await join_source(message.text)
            channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
            redis.hset(f"Mohsen-PostBan-ChannelInfo", channel.id, channel.title)
            redis.sadd(f"Mohsen-PostBan-Sources-{chat_id}-{channel_id}", channel.id)
            redis.sadd(f"Mohsen-PostBan-Sources-{channel.id}", channel_id)
            items = [
                "text", "video", "video_note", "document", "photo", "gif",
                "sticker", "audio", "voice", "location", "contact"
            ]
            for item in items:
                await redis_set_value(f"Settings-{item.capitalize()}AllowedPosts-{chat_id}-{channel_id}", "on")

            answer = answers["add_source_success"].replace("test", channel_name).replace("source", channel.title).replace("members", str(channel.members_count))
            await message.reply(answer, reply_markup=keyboard_buttons("back_to_main"))

    elif await redis_get_value(f"AddPasteText-{chat_id}"):
        if message.text:
            channel_id = await redis_get_value(f"AddPasteText-{chat_id}")
            await redis_set_value(f"Settings-PasteText-{chat_id}-{channel_id}", message.text)
            redis.delete(f"Mohsen-PostBan-AddPasteText-{chat_id}")
            await message.reply(answers["paste_text_saved"], reply_markup=keyboard_buttons("start"))
            await message.reply(answers["content_settings"], reply_markup=inline_buttons("content_settings", chat_id=chat_id, variable=channel_id))

    elif await redis_get_value(f"AddPlacementText-{chat_id}"):
        if message.text:
            key = await redis_get_value(f"PlacementTextKey-{chat_id}")
            if key:
                channel_id = await redis_get_value(f"AddPlacementText-{chat_id}")
                redis.hset(f"Mohsen-PostBan-PlacementTextSettings-{chat_id}-{channel_id}", key, message.text)
                redis.delete(f"Mohsen-PostBan-AddPlacementText-{chat_id}")
                redis.delete(f"Mohsen-PostBan-PlacementTextKey-{chat_id}")
                answer = answers["add_placement_text_saved"].replace("key", key).replace("value", message.text)
                await message.reply(answer, reply_markup=keyboard_buttons("start"))
            else:
                await redis_set_value(f"PlacementTextKey-{chat_id}", message.text)
                await message.reply(answers["add_placement_text_value"].replace("key", message.text), reply_markup=keyboard_buttons("back_to_main"))

    elif await redis_get_value(f"AddAntiAdsWords-{chat_id}"):
        if message.text:
            channel_id = await redis_get_value(f"AddAntiAdsWords-{chat_id}")
            redis.sadd(f"Mohsen-PostBan-AntiAdsWordsSettings-{chat_id}-{channel_id}", message.text)
            answer = "متن شما ذخیره شد. بعدی را ارسال کنید"
            await message.reply(answer, reply_markup=keyboard_buttons("back_to_main"))

    elif await redis_is_on(f"SendMessageToSupport-{chat_id}"):
        username = message.from_user.username
        if username:
            username = "@" + str(username)

        user_info = f"Name : {message.from_user.first_name or ''} {message.from_user.last_name or ''}\nUsername : {username}\nChat Id : `{message.from_user.id}`"
        pm = await app.forward_messages(admins[0], chat_id, message.id)
        await app.send_message(admins[0], user_info)
        redis.hset("Mohsen-PostBan-SenderMessages", str(pm.id), f"{chat_id}*{message.id}")
        await redis_set_value(f"SendMessageToSupport-{chat_id}", "off")
        await message.reply(answers["support_sent"], reply_markup=keyboard_buttons("start"))

    elif message.text == "/start":
        redis.sadd("Mohsen-PostBan-AllUsers", chat_id)
        await message.reply(answers["start"], reply_markup=keyboard_buttons("start"))

    elif message.text.startswith("/start"):
        owner_link = str(message.text.split(" ")[1])
        if owner_link.isdigit() and owner_link != str(chat_id):
            if not redis.sismember("Mohsen-PostBan-AllUsers", chat_id):
                redis.sadd("Mohsen-PostBan-AllUsers", chat_id)
                redis.sadd(f"Mohsen-PostBan-Invitations-{owner_link}", chat_id)

        await message.reply(answers["start"], reply_markup=keyboard_buttons("start"))

    elif message.text == "➕ اضافه کردن کانال":
        if not await check_limit(chat_id, "add_channel"):
            return

        await message.reply(answers["add_channel"], reply_markup=keyboard_buttons("back_to_main"))
        await redis_set_value(f"AddChannel-{chat_id}", "on")

    elif message.text == "📣 کانال های من":
        if redis.scard(f"Mohsen-PostBan-Channels-{chat_id}") == 0:
            await message.reply(answers["channels_none"], reply_markup=keyboard_buttons("start"))
        else:
            await message.reply(answers["channels"], reply_markup=inline_buttons("channels", chat_id))

    elif message.text == "👤 حساب من":
        plan = await redis_get_value(f"Plan-{chat_id}") or "free"
        channels = redis.scard(f"Mohsen-PostBan-Channels-{chat_id}")
        sources = await get_len_sources(chat_id)
        all_posts = redis.llen(f"Mohsen-PostBan-AllPosts-{chat_id}")
        today_posts = redis.llen(f"Mohsen-PostBan-AllPosts-{chat_id}-{datetime.datetime.now().strftime('%Y-%m-%d')}")
        plan_name = plans[plan]["name"]
        max_channels = plans[plan]["max_channels"]
        max_sources = plans[plan]["max_sources"]
        max_posts = plans[plan]["max_posts"]
        max_daily_posts = plans[plan]["max_daily_posts"]
        anti_ads = plans[plan]["anti_ads"]
        confirm_posts = plans[plan]["confirm_posts"]
        free_today_posts = max_daily_posts - today_posts
        answer = (
            answers["account"].replace("channels", str(channels), 1).
            replace("sources", str(sources), 1).
            replace("posts", str(all_posts), 1).
            replace("today_posts", str(today_posts), 1).
            replace("free_today_posts", str(free_today_posts), 1).
            replace("plan_name", str(plan_name), 1).
            replace("max_channels", str(max_channels), 1).
            replace("max_sources", str(max_sources), 1).
            replace("max_posts", str(max_posts), 1).
            replace("max_daily_posts", str(max_daily_posts), 1).
            replace("anti_ads", "✅" if anti_ads else "❌", 1).
            replace("confirm_posts", "✅" if confirm_posts else "❌", 1)
        )
        await message.reply(answer)

    elif message.text == "🛍 خرید اشتراک ویژه":
        for plan in plans:
            if plan == "free":
                continue

            plan_name = plans[plan]["name"]
            max_channels = plans[plan]["max_channels"]
            max_sources = plans[plan]["max_sources"]
            max_posts = plans[plan]["max_posts"]
            max_daily_posts = plans[plan]["max_daily_posts"]
            anti_ads = plans[plan]["anti_ads"]
            confirm_posts = plans[plan]["confirm_posts"]
            price = plans[plan]["price"]
            answer = (
                answers["buy_subscription"].
                replace("plan_name", str(plan_name), 1).
                replace("max_channels", str(max_channels), 1).
                replace("max_sources", str(max_sources), 1).
                replace("max_posts", str(max_posts), 1).
                replace("max_daily_posts", str(max_daily_posts), 1).
                replace("anti_ads", "✅" if anti_ads else "❌", 1).
                replace("confirm_posts", "✅" if confirm_posts else "❌", 1).
                replace("price", price)
            )
            await message.reply(answer, reply_markup=inline_buttons("buy_subscription", variable=plan))

    elif message.text == "💵 مشارکت در فروش":
        invite_count = redis.scard(f"Mohsen-PostBan-Invitations-{chat_id}")
        wallet = await redis_get_value(f"Wallet-{chat_id}") or "0"
        answer = (
            answers["participation_sales"].
            replace("invite_count", str(invite_count), 1).
            replace("wallet", str(wallet), 1)
        )
        await message.reply(answer, reply_markup=keyboard_buttons("participation_sales"))

    elif message.text == "📜 دریافت بنر دعوت":
        info = await app.get_me()
        link = f"https://t.me/{info.username}?start={chat_id}"
        await message.reply(answers["invite_banner"].replace("link", link))

    elif message.text == "❔ راهنما":
        await message.reply(answers["help"])

    elif message.text == "📚 قوانین و مقررات":
        await message.reply(answers["rules"])

    elif message.text == "💻 پشتیبانی":
        await message.reply(answers["support"], reply_markup=keyboard_buttons("back_to_main"))
        await redis_set_value(f"SendMessageToSupport-{chat_id}", "on")


def keyboard_buttons(key):
    if key == "start":
        markup = ReplyKeyboardMarkup([
            [KeyboardButton("📣 کانال های من"), KeyboardButton("➕ اضافه کردن کانال")],
            [KeyboardButton("👤 حساب من"), KeyboardButton("🛍 خرید اشتراک ویژه")],
            [KeyboardButton("💵 مشارکت در فروش"), KeyboardButton("💻 پشتیبانی")],
            [KeyboardButton("📚 قوانین و مقررات"), KeyboardButton("❔ راهنما")]
        ], resize_keyboard=True)
        return markup

    elif key == "back_to_main":
        markup = ReplyKeyboardMarkup([
            [KeyboardButton("➡️ برگشت")]
        ], resize_keyboard=True)
        return markup

    elif key == "participation_sales":
        markup = ReplyKeyboardMarkup([
            [KeyboardButton("📜 دریافت بنر دعوت")],
            [KeyboardButton("➡️ برگشت")]
        ], resize_keyboard=True)
        return markup

    elif key == "admin_start":
        markup = ReplyKeyboardMarkup([
            [KeyboardButton("💳 افزودن شماره کارت"), KeyboardButton("📊 آمار ربات")],
            [KeyboardButton("⚙️ تنظیمات جوین اجباری"), KeyboardButton("🕹 تغییر پلن کاربر")]
        ], resize_keyboard=True)
        return markup


def inline_buttons(key, chat_id=None, variable=None):
    if key == "channels":
        channels = list(redis.smembers(f"Mohsen-PostBan-Channels-{chat_id}"))
        buttons = []
        for channel in channels:
            button_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel)
            buttons.append([InlineKeyboardButton(text=button_name, callback_data=f"channel:{channel}")])

        markup = InlineKeyboardMarkup(buttons)
        return markup

    elif key == "buy_subscription":
        markup = InlineKeyboardMarkup([[InlineKeyboardButton(text="💳 خرید بسته", callback_data=f"buy_subscription:{variable}")]])
        return markup

    elif key == "open_channel":
        status = redis.get(f"Mohsen-PostBan-Status-{chat_id}-{variable}")
        status_text = "❌ غیر فعال کردن" if status == "on" else "✅ فعال کردن"
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text=status_text, callback_data=f"status_channel:{variable}")],
            [InlineKeyboardButton(text="📁 مدیریت منبع ها", callback_data=f"manage_sources:{variable}"), InlineKeyboardButton(text="📁 اضافه کردن منبع", callback_data=f"add_sources:{variable}")],
            [InlineKeyboardButton(text="⚙️ تنظیمات محتوا", callback_data=f"content_settings:{variable}")],
            [InlineKeyboardButton(text="🗑 حذف کانال", callback_data=f"delete_channel:{variable}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data="back_to_channels")]
        ])
        return markup

    elif key == "source_list":
        buttons = [[InlineKeyboardButton(text=redis.hget("Mohsen-PostBan-ChannelInfo", channel), callback_data=f"open_source:{channel}:{variable}")] for channel in redis.smembers(f"Mohsen-PostBan-Sources-{chat_id}-{variable}")]
        buttons.append([InlineKeyboardButton(text="➡️ برگشت", callback_data=f"channel:{variable}")])
        markup = InlineKeyboardMarkup(buttons)
        return markup

    elif key == "open_source":
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text="🗑 حذف منبع", callback_data=f"delete_source:{variable}:{chat_id}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"manage_sources:{variable}")]
        ])
        return markup

    elif key == "content_settings":
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text="🔑 مخفی کردن منبع پیام ها", callback_data=f"hide_source_message:{variable}")],
            [InlineKeyboardButton(text="🕹 چسباندن آیدی کانال به پیام ها", callback_data=f"paste_username:{variable}")],
            [InlineKeyboardButton(text="🖲 تایید پست ها", callback_data=f"confirm_posts:{variable}"), InlineKeyboardButton(text="🧲 تشخیص تبلیغات", callback_data=f"anti_ads:{variable}")],
            [InlineKeyboardButton(text="😈 کلمات تشخیص تبلیغات", callback_data=f"words_anti_ads:{variable}")],
            [InlineKeyboardButton(text="📮 پست های مجاز", callback_data=f"allowed_posts:{variable}")],
            [InlineKeyboardButton(text="📝 چسباندن متن به انتهای پیام ها", callback_data=f"paste_text:{variable}")],
            [InlineKeyboardButton(text="✂️ جایگزاری در متن پیام ها", callback_data=f"placement_text:{variable}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"channel:{variable}")]
        ])
        return markup

    elif key == "hide_source_messages":
        status = redis.get(f"Mohsen-PostBan-Settings-HideSourceMessage-{chat_id}-{variable}")
        status_text = "❌ غیر فعال کردن" if status == "on" else "✅ فعال کردن"
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text=status_text, callback_data=f"action_hide_source_message:{variable}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"content_settings:{variable}")]
        ])
        return markup

    elif key == "paste_username":
        status = redis.get(f"Mohsen-PostBan-Settings-PasteUsername-{chat_id}-{variable}")
        status_text = "❌ غیر فعال کردن" if status == "on" else "✅ فعال کردن"
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text=status_text, callback_data=f"action_paste_username:{variable}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"content_settings:{variable}")]
        ])
        return markup

    elif key == "confirm_posts":
        status = redis.get(f"Mohsen-PostBan-Settings-ConfirmPosts-{chat_id}-{variable}")
        status_text = "❌ غیر فعال کردن" if status == "on" else "✅ فعال کردن"
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text=status_text, callback_data=f"action_confirm_posts:{variable}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"content_settings:{variable}")]
        ])
        return markup

    elif key == "anti_ads":
        status = redis.get(f"Mohsen-PostBan-Settings-AntiAds-{chat_id}-{variable}")
        status_text = "❌ غیر فعال کردن" if status == "on" else "✅ فعال کردن"
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text=status_text, callback_data=f"action_anti_ads:{variable}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"content_settings:{variable}")]
        ])
        return markup

    elif key == "allowed_posts":
        items = {
            "text": "متن", "video": "ویدیو", "video_note": "ویدیو دایره ای", "document": "فایل",
            "photo": "عکس", "gif": "گیف", "sticker": "استیکر", "audio": "موزیک",
            "voice": "ویس", "location": "لوکیشن", "contact": "مخاطب"
        }
        buttons = []
        for item in items:
            status = redis.get(f"Mohsen-PostBan-Settings-{item.capitalize()}AllowedPosts-{chat_id}-{variable}")
            status_text = f"✅ {items[item]}" if status == "on" else f"❌ {items[item]}"
            buttons.append([InlineKeyboardButton(text=status_text, callback_data=f"action_allowed_posts:{item}:{variable}")])

        buttons.append([InlineKeyboardButton(text="➡️ برگشت", callback_data=f"content_settings:{variable}")])
        markup = InlineKeyboardMarkup(buttons)
        return markup

    elif key == "paste_text":
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text="✍️ تغییر متن", callback_data=f"action_paste_text:{variable}")],
            [InlineKeyboardButton(text="🗑 حذف متن", callback_data=f"action_delete_paste_text:{variable}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"content_settings:{variable}")]
        ])
        return markup

    elif key == "placement_text":
        items = redis.hgetall(f"Mohsen-PostBan-PlacementTextSettings-{chat_id}-{variable}")
        buttons = [[InlineKeyboardButton(text=item, callback_data=f"action_placement_text:{variable}:{item}")] for item in items]
        buttons.append([InlineKeyboardButton(text="➕ جای گزاری جدید", callback_data=f"add_placement_text:{variable}")])
        buttons.append([InlineKeyboardButton(text="➡️ برگشت", callback_data=f"content_settings:{variable}")])
        markup = InlineKeyboardMarkup(buttons)
        return markup

    elif key == "words_anti_ads":
        items = redis.smembers(f"Mohsen-PostBan-AntiAdsWordsSettings-{chat_id}-{variable}")
        buttons = []
        for item in items:
            item_hash = hashlib.md5(item.encode('utf-8')).hexdigest()[:10]
            hash_callback_data[item_hash] = item
            callback_data = f"action_anti_ads_words:{variable}:{item_hash}"
            buttons.append([InlineKeyboardButton(text=item, callback_data=callback_data)])

        buttons.append([InlineKeyboardButton(text="➕ جای گزاری جدید", callback_data=f"add_anti_ads_words:{variable}")])
        buttons.append([InlineKeyboardButton(text="➡️ برگشت", callback_data=f"content_settings:{variable}")])
        markup = InlineKeyboardMarkup(buttons)
        return markup

    elif key == "action_anti_ads_words":
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text="🗑 حذف آیتم", callback_data=f"action_delete_anti_ads_words:{variable}:{chat_id}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"words_anti_ads:{variable}")]
        ])
        return markup

    elif key == "action_placement_text":
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text="🗑 حذف آیتم", callback_data=f"action_delete_placement_text:{variable}:{chat_id}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data=f"placement_text:{variable}")]
        ])
        return markup

    elif key == "user_plan":
        user_plan = redis.get(f"Mohsen-PostBan-Plan-{chat_id}") or "free"
        buttons = []
        for item in plans:
            plan_name = plans[item]["name"]
            if user_plan == item:
                plan_name += " ✅"

            buttons.append([InlineKeyboardButton(text=plan_name, callback_data=f"change_user_plan:{chat_id}:{item}")])

        markup = InlineKeyboardMarkup(buttons)
        return markup

    elif key == "admin_force_join":
        force_join = redis.get(f"Mohsen-PostBan-ForceJoin") or "off"
        buttons = []
        if force_join == "on":
            text = "خاموش کردن ❌"
        else:
            text = "روشن کردن ✅"

        buttons.append([InlineKeyboardButton(text=text, callback_data="action_force_join"), InlineKeyboardButton(text="➕ افزودن چنل", callback_data="add_force_join_channel")])
        for channel in redis.smembers("Mohsen-PostBan-ForceJoinChannels"):
            buttons.append([InlineKeyboardButton(text=channel, callback_data=f"manage_force_join_channel:{channel}")])

        markup = InlineKeyboardMarkup(buttons)
        return markup

    elif key == "manage_force_join_channel":
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text="🗑 حذف آیتم", callback_data=f"action_delete_force_join:{chat_id}")],
            [InlineKeyboardButton(text="➡️ برگشت", callback_data="back_to_force_join")]
        ])
        return markup

    elif key == "send_post":
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton(text="✅ منتشر شود", callback_data=f"send_post:{chat_id}:{variable}")],
            [InlineKeyboardButton(text="❌ خیر", callback_data="cancel_send_post")]
        ])
        return markup

    elif key == "send_receipt":
        markup = InlineKeyboardMarkup([[InlineKeyboardButton(text="✅ ارسال فیش واریزی", callback_data="send_receipt")]])
        return markup


async def check_channel(channel, chat_id):
    if "@" not in channel:
        return False

    try:
        info = await app.get_chat_member(channel, bot_id)
        if info.privileges:
            if not info.privileges.can_post_messages:
                return False
        else:
            return False

        user = await app.get_chat_member(channel, chat_id)
        if user.privileges:
            if user.privileges.can_post_messages:
                return True

        return False

    except Exception:
        return False


async def check_source(channel):
    try:
        info = await helper.get_chat(channel)
        return info

    except Exception:
        return False


async def join_source(channel):
    try:
        info = await helper.join_chat(channel)
        return info

    except Exception:
        return False


async def check_force_join(chat_id):
    if not await redis_is_on("ForceJoin"):
        return True

    for channel in redis.smembers("Mohsen-PostBan-ForceJoinChannels"):
        try:
            await app.get_chat_member(channel, chat_id)

        except Exception:
            return False

    return True


async def force_join_message(chat_id):
    buttons = []
    for channel in redis.smembers("Mohsen-PostBan-ForceJoinChannels"):
        url = redis.hget("Mohsen-PostBan-ForceJoinButtons", channel)
        buttons.append([InlineKeyboardButton(text="عضو شدن", url=url)])

    buttons.append([InlineKeyboardButton(text="عضو شدم ✅", callback_data="check_force_join_user")])
    await app.send_message(
        chat_id,
        "لطفا در کانال های زیر عضو شوید و سپس دکمه عضو شدم را کلیک کنید !",
        reply_markup=InlineKeyboardMarkup(buttons)
    )


async def get_len_sources(chat_id):
    counter = 0
    for channel in redis.smembers(f"Mohsen-PostBan-Channels-{chat_id}"):
        counter += redis.scard(f"Mohsen-PostBan-Sources-{chat_id}-{channel}")

    return counter


async def check_limit(chat_id, key):
    plan = await redis_get_value(f"Plan-{chat_id}") or "free"
    plan_name = plans[plan]["name"]

    if key == "add_channel":
        channels = redis.scard(f"Mohsen-PostBan-Channels-{chat_id}")
        max_channels = plans[plan]["max_channels"]
        if channels < max_channels:
            return True

        answer = (
            answers["limit_error"].
            replace("plan", plan_name).
            replace("counter", str(max_channels)).
            replace("action", "کانال")
        )
        await app.send_message(chat_id, answer)

    elif key == "add_source":
        sources = await get_len_sources(chat_id)
        max_sources = plans[plan]["max_sources"]
        if sources < max_sources:
            return True

        answer = (
            answers["limit_error"].
            replace("plan", plan_name).
            replace("counter", str(max_sources)).
            replace("action", "منبع")
        )
        await app.send_message(chat_id, answer)


async def channel_info(channel_id, chat_id):
    channel_name = redis.hget("Mohsen-PostBan-ChannelInfo", channel_id)
    status = await redis_is_on(f"Status-{chat_id}-{channel_id}")
    sources = []
    for channel in redis.smembers(f"Mohsen-PostBan-Sources-{chat_id}-{channel_id}"):
        sources.append(redis.hget("Mohsen-PostBan-ChannelInfo", channel))

    all_posts = redis.llen(f"Mohsen-PostBan-AllPosts-{chat_id}-{channel_id}")
    today_posts = redis.llen(f"Mohsen-PostBan-AllPosts-{chat_id}-{channel_id}-{datetime.datetime.now().strftime('%Y-%m-%d')}")
    answer = (
        answers["open_channel"].
        replace("channel_name", str(channel_name), 1).
        replace("status", "✅" if status else "❌", 1).
        replace("sources", str(sources), 1).
        replace("posts", str(all_posts), 1).
        replace("today_posts", str(today_posts), 1)
    )
    return answer


def is_ad(message, chat_id, channel_id):
    # add_keywords = [
    #     "رایگان", "تخفیف", "خرید", "فروش", "جایزه", "ثبت‌ نام",
    #     "عضویت", "کلیک", "همین حالا", "مشتری", "هدیه", "پیشنهاد ویژه",
    #     "کسب درآمد", "درآمد", "ارزان", "کانال ما", "بنر", "پشتیبانی",
    #     "t.me/", "http", ".ir", ".com", ".org"
    # ]
    # ad_domains = [
    #     "t.me", "instagram.com", "aparat.com", "bit.ly", "linktr.ee",
    #     "eitaa.com", "rubika.ir", "youtube.com", "tiktok.com", "snapchat.com",
    #     "facebook.com", "discord.gg", "wa.me", "telegram.me"
    # ]

    add_keywords = redis.smembers(f"Mohsen-PostBan-AntiAdsWordsSettings-{chat_id}-{channel_id}")
    text = message.text or message.caption or ""
    text = text.lower()

    # urls = re.findall(r'https?://[^\s]+', text)
    # for url in urls:
    #     for domain in ad_domains:
    #         if domain in url:
    #             return True

    # entities = message.entities or message.caption_entities or []
    # for ent in entities:
    #     if ent.type == MessageEntityType.TEXT_LINK:
    #         url = ent.url.lower()
    #         for domain in ad_domains:
    #             if domain in url:
    #                 return True

    for keyword in add_keywords:
        if keyword in text:
            return True

    return False


async def messages_from_helper(message):
    media_group_id = message.media_group_id
    if media_group_id:
        album_buffers.setdefault(media_group_id, []).append(message)

    if not message.reply_to_message or not message.text or "-100" not in message.text:
        return

    channel_id = message.text
    channels = redis.smembers(f"Mohsen-PostBan-Sources-{channel_id}")
    is_source_unusable = True
    for channel in channels:
        owner_channel = redis.hget("Mohsen-PostBan-ChannelOwner", channel)
        if not redis.sismember(f"Mohsen-PostBan-Sources-{owner_channel}-{channel}", channel_id):
            continue

        is_source_unusable = False
        if not await redis_is_on(f"Status-{owner_channel}-{channel}"):
            continue

        post_receiver = channel
        plan = await redis_get_value(f"Plan-{owner_channel}") or "free"
        max_posts = plans[plan]["max_posts"]
        max_daily_posts = plans[plan]["max_daily_posts"]
        anti_ads = plans[plan]["anti_ads"]
        confirm_posts = plans[plan]["confirm_posts"]
        all_posts = redis.llen(f"Mohsen-PostBan-AllPosts-{owner_channel}")
        today_posts = redis.llen(f"Mohsen-PostBan-AllPosts-{owner_channel}-{datetime.datetime.now().strftime('%Y-%m-%d')}")
        free_today_posts = max_daily_posts - today_posts

        if all_posts >= max_posts or today_posts >= free_today_posts:
            print("filter max post")
            continue

        items = [
            "text", "video", "video_note", "document", "photo", "gif",
            "sticker", "audio", "voice", "location", "contact"
        ]
        pass_post = False
        for item in items:
            if await redis_is_on(f"Settings-{item.capitalize()}AllowedPosts-{owner_channel}-{channel}"):
                continue

            if item == "text" and message.reply_to_message.text:
                pass_post = True
                break

            elif item == "video" and message.reply_to_message.video:
                pass_post = True
                break

            elif item == "video_note" and message.reply_to_message.video_note:
                pass_post = True
                break

            elif item == "document" and message.reply_to_message.document:
                pass_post = True
                break

            elif item == "photo" and message.reply_to_message.photo:
                pass_post = True
                break

            elif item == "gif" and message.reply_to_message.animation:
                pass_post = True
                break

            elif item == "sticker" and message.reply_to_message.sticker:
                pass_post = True
                break

            elif item == "audio" and message.reply_to_message.audio:
                pass_post = True
                break

            elif item == "voice" and message.reply_to_message.voice:
                pass_post = True
                break

            elif item == "contact" and message.reply_to_message.contact:
                pass_post = True
                break

        if pass_post:
            print("filter pass post")
            continue

        if confirm_posts:
            if await redis_is_on(f"Settings-ConfirmPosts-{owner_channel}-{channel}"):
                post_receiver = owner_channel

        origin_channel_name = redis.hget("Mohsen-PostBan-ChannelInfo", channel)
        source_channel_name = redis.hget("Mohsen-PostBan-ChannelInfo", channel_id)
        origin_channel_username = redis.hget("Mohsen-PostBan-ChannelUsername", channel)

        text = ""
        is_media = False
        if message.reply_to_message.text:
            text = message.reply_to_message.text

        elif message.reply_to_message.caption:
            is_media = True
            text = message.reply_to_message.caption

        else:
            is_media = True

        if not text:
            messages = album_buffers.get(message.reply_to_message.media_group_id) or []
            for i, msg in enumerate(messages):
                text = msg.caption
                if text:
                    break

        if await redis_is_on(f"Settings-HideSourceMessage-{owner_channel}-{channel}"):
            pattern = r"(https?://)?(t\.me|telegram\.me)/\S+|@[a-zA-Z0-9_]+"
            text = text or ""
            text = re.sub(pattern, origin_channel_username, text)

        placement_texts = redis.hgetall(f"Mohsen-PostBan-PlacementTextSettings-{owner_channel}-{channel}")
        for key in placement_texts:
            if key in text:
                value = redis.hget(f"Mohsen-PostBan-PlacementTextSettings-{owner_channel}-{channel}", key)
                text = text.replace(key, value)

        if await redis_is_on(f"Settings-PasteUsername-{owner_channel}-{channel}"):
            text = text + "\n\n" + str(origin_channel_username)

        paste_text = await redis_get_value(f"Settings-PasteText-{owner_channel}-{channel}")
        if paste_text:
            text = text + "\n\n" + paste_text

        if len(text) > 1024:
            text = text[:1024]

        post_is_ad = False
        if anti_ads:
            if await redis_is_on(f"Settings-AntiAds-{owner_channel}-{channel}"):
                if is_ad(message.reply_to_message, owner_channel, channel):
                    post_is_ad = True
                    post_receiver = owner_channel

        reply_to_message_id = None
        if message.reply_to_message.reply_to_message_id:
            reply_to_message_id = redis.hget(f"Mohsen-PostBan-SourcePostMessageId-{owner_channel}", message.reply_to_message.reply_to_message_id)
            if reply_to_message_id:
                reply_to_message_id = int(reply_to_message_id)

        try:
            if is_media:
                if message.reply_to_message.media_group_id:
                    messages = album_buffers.pop(message.reply_to_message.media_group_id, [])
                    if not messages:
                        return

                    media_group = []
                    for i, msg in enumerate(messages):
                        media = msg.photo or msg.video
                        caption = text if i == len(messages) - 1 else None
                        if msg.photo:
                            media_group.append(InputMediaPhoto(media.file_id, caption=caption))
                        elif msg.video:
                            media_group.append(InputMediaVideo(media.file_id, caption=caption))

                    if media_group:
                        pm_list = await app.send_media_group(chat_id=int(post_receiver), media=media_group)
                        pm = pm_list[-1]
                else:
                    pm = await app.copy_message(
                        chat_id=int(post_receiver),
                        from_chat_id=int(message.chat.id),
                        message_id=message.reply_to_message.id,
                        caption=text,
                        reply_to_message_id=reply_to_message_id
                    )
            else:
                pm = await app.send_message(
                    chat_id=int(post_receiver),
                    text=text,
                    reply_to_message_id=reply_to_message_id
                )

            redis.rpush(f"Mohsen-PostBan-AllPostsSource-{owner_channel}-{channel}-{channel_id}", pm.id)
            redis.rpush(f"Mohsen-PostBan-AllPostsSource-{owner_channel}-{channel}-{channel_id}-{datetime.datetime.now().strftime('%Y-%m-%d')}", pm.id)
            redis.rpush(f"Mohsen-PostBan-AllPosts-{owner_channel}", pm.id)
            redis.rpush(f"Mohsen-PostBan-AllPosts-{owner_channel}-{datetime.datetime.now().strftime('%Y-%m-%d')}", pm.id)
            redis.rpush(f"Mohsen-PostBan-AllPosts-{owner_channel}-{channel}", pm.id)
            redis.rpush(f"Mohsen-PostBan-AllPosts-{owner_channel}-{channel}-{datetime.datetime.now().strftime('%Y-%m-%d')}", pm.id)
            redis.hset(f"Mohsen-PostBan-SourcePostMessageId-{owner_channel}", message.reply_to_message.id, pm.id)

            if post_receiver == owner_channel:
                confirm_text = f"آیا پست بالا را که از کانال {source_channel_name} دریافت شده تایید میکنید تا در کانال {origin_channel_name} ارسال شود ؟"
                if post_is_ad:
                    confirm_text += "\n\n#تبلیغ"

                await app.send_message(chat_id=int(owner_channel), text=confirm_text, reply_markup=inline_buttons("send_post", chat_id=channel, variable=str(pm.id)))

        except ChatWriteForbidden:
            pass

        except Exception as e:
            print(owner_channel, channel, channel_id, e)
            # await app.send_message(admins[0], f"{owner_channel, channel, channel_id, e}")

    if is_source_unusable:
        print(f"This source {channel_id} is unusable !")
        redis.delete(f"Mohsen-PostBan-Sources-{channel_id}")


async def process_album_later(media_group_id):
    try:
        await asyncio.sleep(3)
    except asyncio.CancelledError:
        return

    messages = album_buffers.pop(media_group_id, [])
    album_tasks.pop(media_group_id, None)

    if not messages:
        return

    # مرتب‌سازی پیام‌ها برای حفظ ترتیب واقعی آلبوم
    messages.sort(key=lambda x: x.id)

    chat_id = messages[0].chat.id

    # استخراج کپشن از اولین پیام معتبر
    caption = None
    for msg in messages:
        if msg.caption:
            caption = msg.caption[:1024]
            break

    media_group = []
    for i, msg in enumerate(messages):
        media = msg.photo or msg.video
        if not media:
            continue

        if msg.photo:
            media_group.append(
                InputMediaPhoto(
                    media.file_id,
                    caption=caption if i == 0 else None
                )
            )
        elif msg.video:
            media_group.append(
                InputMediaVideo(
                    media.file_id,
                    caption=caption if i == 0 else None
                )
            )

    if not media_group:
        return

    # ارسال آلبوم به bot/helper
    pm_list = await helper.send_media_group(
        chat_id=bot_username,  # عددی امن
        media=media_group
    )

    if not pm_list:
        return

    latest_pm = pm_list[-1]

    # map کردن همه message_id های آلبوم به پیام نهایی
    for msg in messages:
        redis.hset(
            f"Mohsen-PostBan-SourcePostMessageId-{chat_id}",
            msg.id,
            latest_pm.id
        )

    # ارسال شناسه کانال برای bot
    await latest_pm.reply(str(chat_id))


@helper.on_message()
async def handler(_, message):
    try:
        if not message.chat.type == ChatType.CHANNEL:
            return

        chat_id = message.chat.id
        if redis.scard(f"Mohsen-PostBan-Sources-{chat_id}") == 0:
            return

        origin_message = None
        if message.reply_to_message:
            origin_message = redis.hget(f"Mohsen-PostBan-SourcePostMessageId-{chat_id}", message.reply_to_message.id)
            if origin_message:
                origin_message = int(origin_message)

        media_group_id = message.media_group_id
        if not media_group_id:
            pm = await helper.copy_message(bot_username, chat_id, message.id, reply_to_message_id=origin_message)
            if pm:
                redis.hset(f"Mohsen-PostBan-SourcePostMessageId-{chat_id}", message.id, pm.id)
                await pm.reply(str(chat_id))
        else:
            album_buffers.setdefault(media_group_id, []).append(message)
            if media_group_id in album_tasks:
                album_tasks[media_group_id].cancel()
            album_tasks[media_group_id] = asyncio.create_task(process_album_later(media_group_id))

    except Exception as e:
        await app.send_message(admins[0], str(e) + "\n\nHelper main")
        print(e, "\nHelper")


@app.on_message(filters=filters.private)
async def handler(_, message):
    if message.chat.id in admins:
        await admin_commands(message)

    elif str(message.chat.id) == str(helper_id):
        await messages_from_helper(message)

    else:
        await user_commands(message)


@app.on_callback_query()
async def handler(_, message):
    data = message.data
    chat_id = message.message.chat.id

    if data.startswith("channel:"):
        channel_id = data.split(":")[1]
        answer = await channel_info(channel_id, chat_id)
        await message.message.edit(answer, reply_markup=inline_buttons("open_channel", chat_id=chat_id, variable=channel_id))

    elif data.startswith("status_channel:"):
        channel_id = data.split(":")[1]
        if await redis_is_on(f"Status-{chat_id}-{channel_id}"):
            await redis_set_value(f"Status-{chat_id}-{channel_id}", "off")
        else:
            await redis_set_value(f"Status-{chat_id}-{channel_id}", "on")

        answer = await channel_info(channel_id, chat_id)
        await message.message.edit(answer, reply_markup=inline_buttons("open_channel", chat_id=chat_id, variable=channel_id))

    elif data.startswith("delete_channel:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        redis.srem(f"Mohsen-PostBan-Channels-{chat_id}", channel_id)
        redis.delete(f"Mohsen-PostBan-Sources-{chat_id}-{channel_id}")
        await redis_set_value(f"Status-{chat_id}-{channel_id}", "off")
        await message.message.edit(answers["channel_deleted"].replace("test", channel_name), reply_markup=keyboard_buttons("start"))

    elif data.startswith("add_sources:"):
        if not await check_limit(chat_id, "add_source"):
            return

        channel_id = data.split(":")[1]
        await redis_set_value(f"AddSource-{chat_id}", "on")
        await redis_set_value(f"TempChannel-{chat_id}", channel_id)
        await message.message.delete()
        await app.send_message(chat_id, answers["add_source"], reply_markup=keyboard_buttons("back_to_main"))

    elif data.startswith("manage_sources:"):
        channel_id = data.split(":")[1]
        if redis.scard(f"Mohsen-PostBan-Sources-{chat_id}-{channel_id}") == 0:
            await app.answer_callback_query(message.id, answers["source_is_empty"], show_alert=True)
            return

        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        await message.message.edit(answers["source_list"].replace("channel", channel_name), reply_markup=inline_buttons("source_list", chat_id=chat_id, variable=channel_id))

    elif data.startswith("open_source:"):
        source_id = data.split(":")[1]
        channel_id = data.split(":")[2]
        source_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", source_id)
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        all_posts = redis.llen(f"Mohsen-PostBan-AllPostsSource-{chat_id}-{channel_id}-{source_id}")
        today_posts = redis.llen(f"Mohsen-PostBan-AllPostsSource-{chat_id}-{channel_id}-{source_id}-{datetime.datetime.now().strftime('%Y-%m-%d')}")
        answer = (
            answers["source_info"].
            replace("source", str(source_name), 1).
            replace("channel", str(channel_name), 1).
            replace("all_posts", str(all_posts), 1).
            replace("today_posts", str(today_posts), 1)
        )
        await message.message.edit(answer, reply_markup=inline_buttons("open_source", chat_id=source_id, variable=channel_id))

    elif data.startswith("delete_source:"):
        channel_id = data.split(":")[1]
        source_id = data.split(":")[2]
        redis.srem(f"Mohsen-PostBan-Sources-{chat_id}-{channel_id}", source_id)
        answer = await channel_info(channel_id, chat_id)
        await message.message.edit(answer, reply_markup=inline_buttons("open_channel", chat_id=chat_id, variable=channel_id))

    elif data.startswith("content_settings:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        await message.message.edit(answers["content_settings"].replace("channel", channel_name), reply_markup=inline_buttons("content_settings", chat_id=chat_id, variable=channel_id))

    elif data.startswith("hide_source_message:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        status = "✅" if await redis_is_on(f"Settings-HideSourceMessage-{chat_id}-{channel_id}") else "❌"
        answer = (
            answers["hide_source_message"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("hide_source_messages", chat_id=chat_id, variable=channel_id))

    elif data.startswith("action_hide_source_message:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        if await redis_is_on(f"Settings-HideSourceMessage-{chat_id}-{channel_id}"):
            await redis_set_value(f"Settings-HideSourceMessage-{chat_id}-{channel_id}", "off")
            status = "❌"
        else:
            await redis_set_value(f"Settings-HideSourceMessage-{chat_id}-{channel_id}", "on")
            status = "✅"

        answer = (
            answers["hide_source_message"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("hide_source_messages", chat_id=chat_id, variable=channel_id))

    elif data.startswith("paste_username:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        status = "✅" if await redis_is_on(f"Settings-PasteUsername-{chat_id}-{channel_id}") else "❌"
        answer = (
            answers["paste_username"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("paste_username", chat_id=chat_id, variable=channel_id))

    elif data.startswith("action_paste_username:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        if await redis_is_on(f"Settings-PasteUsername-{chat_id}-{channel_id}"):
            await redis_set_value(f"Settings-PasteUsername-{chat_id}-{channel_id}", "off")
            status = "❌"
        else:
            await redis_set_value(f"Settings-PasteUsername-{chat_id}-{channel_id}", "on")
            status = "✅"

        answer = (
            answers["paste_username"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("paste_username", chat_id=chat_id, variable=channel_id))

    elif data.startswith("confirm_posts:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        status = "✅" if await redis_is_on(f"Settings-ConfirmPosts-{chat_id}-{channel_id}") else "❌"
        answer = (
            answers["confirm_posts"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("confirm_posts", chat_id=chat_id, variable=channel_id))

    elif data.startswith("action_confirm_posts:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        if await redis_is_on(f"Settings-ConfirmPosts-{chat_id}-{channel_id}"):
            await redis_set_value(f"Settings-ConfirmPosts-{chat_id}-{channel_id}", "off")
            status = "❌"
        else:
            await redis_set_value(f"Settings-ConfirmPosts-{chat_id}-{channel_id}", "on")
            status = "✅"

        answer = (
            answers["confirm_posts"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("confirm_posts", chat_id=chat_id, variable=channel_id))

    elif data.startswith("anti_ads:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        status = "✅" if await redis_is_on(f"Settings-AntiAds-{chat_id}-{channel_id}") else "❌"
        answer = (
            answers["anti_ads"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("anti_ads", chat_id=chat_id, variable=channel_id))

    elif data.startswith("action_anti_ads:"):
        plan = await redis_get_value(f"Plan-{chat_id}") or "free"
        anti_ads = plans[plan]["anti_ads"]
        if not anti_ads:
            return await app.answer_callback_query(message.id, answers["access_denied"], show_alert=True)

        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        if await redis_is_on(f"Settings-AntiAds-{chat_id}-{channel_id}"):
            await redis_set_value(f"Settings-AntiAds-{chat_id}-{channel_id}", "off")
            status = "❌"
        else:
            await redis_set_value(f"Settings-AntiAds-{chat_id}-{channel_id}", "on")
            status = "✅"

        answer = (
            answers["anti_ads"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("anti_ads", chat_id=chat_id, variable=channel_id))

    elif data.startswith("words_anti_ads:"):
        channel_id = data.split(":")[1]
        await message.message.edit(answers["words_anti_ads"], reply_markup=inline_buttons("words_anti_ads", chat_id=chat_id, variable=channel_id))

    elif data.startswith("add_anti_ads_words:"):
        channel_id = data.split(":")[1]
        await redis_set_value(f"AddAntiAdsWords-{chat_id}", channel_id)
        await message.message.delete()
        await app.send_message(chat_id, answers["add_anti_ads_words"], reply_markup=keyboard_buttons("back_to_main"))

    elif data.startswith("action_anti_ads_words:"):
        channel_id = data.split(":")[1]
        key = data.split(":")[2]
        answer = "🔸 در این بخش می‌توانید کلمه یا متن را حذف کنید."
        await message.message.edit(answer, reply_markup=inline_buttons("action_anti_ads_words", key, variable=channel_id))

    elif data.startswith("action_delete_anti_ads_words:"):
        channel_id = data.split(":")[1]
        key = hash_callback_data[data.split(":")[2]]
        redis.srem(f"Mohsen-PostBan-AntiAdsWordsSettings-{chat_id}-{channel_id}", key)
        await app.answer_callback_query(message.id, answers["delete_paste_text"], show_alert=True)
        await message.message.edit(answers["words_anti_ads"], reply_markup=inline_buttons("words_anti_ads", chat_id, variable=channel_id))

    elif data.startswith("allowed_posts:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        answer = (
            answers["allowed_posts"].
            replace("channel", str(channel_name))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("allowed_posts", chat_id=chat_id, variable=channel_id))

    elif data.startswith("action_allowed_posts:"):
        key = str(data.split(":")[1])
        channel_id = data.split(":")[2]
        if await redis_is_on(f"Settings-{key.capitalize()}AllowedPosts-{chat_id}-{channel_id}"):
            await redis_set_value(f"Settings-{key.capitalize()}AllowedPosts-{chat_id}-{channel_id}", "off")
        else:
            await redis_set_value(f"Settings-{key.capitalize()}AllowedPosts-{chat_id}-{channel_id}", "on")

        await app.edit_message_reply_markup(chat_id, message.message.id, reply_markup=inline_buttons("allowed_posts", chat_id=chat_id, variable=channel_id))

    elif data.startswith("paste_text:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        status = await redis_get_value(f"Settings-PasteText-{chat_id}-{channel_id}") or "بدون متن"
        answer = (
            answers["paste_text"].
            replace("channel", str(channel_name)).
            replace("status", str(status))
        )
        await message.message.edit(answer, reply_markup=inline_buttons("paste_text", chat_id=chat_id, variable=channel_id))

    elif data.startswith("action_paste_text:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        await redis_set_value(f"AddPasteText-{chat_id}", channel_id)
        await message.message.delete()
        await app.send_message(chat_id, answers["change_paste_text"].replace("channel", channel_name), reply_markup=keyboard_buttons("back_to_main"))

    elif data.startswith("action_delete_paste_text:"):
        channel_id = data.split(":")[1]
        redis.delete(f"Mohsen-PostBan-Settings-PasteText-{chat_id}-{channel_id}")
        await app.answer_callback_query(message.id, answers["delete_paste_text"], show_alert=True)
        await message.message.edit(answers["content_settings"], reply_markup=inline_buttons("content_settings", chat_id=chat_id, variable=channel_id))

    elif data.startswith("placement_text:"):
        channel_id = data.split(":")[1]
        channel_name = redis.hget(f"Mohsen-PostBan-ChannelInfo", channel_id)
        await message.message.edit(answers["placement_text"].replace("channel", channel_name), reply_markup=inline_buttons("placement_text", chat_id=chat_id, variable=channel_id))

    elif data.startswith("add_placement_text:"):
        channel_id = data.split(":")[1]
        await redis_set_value(f"AddPlacementText-{chat_id}", channel_id)
        await message.message.delete()
        await app.send_message(chat_id, answers["add_placement_text_key"], reply_markup=keyboard_buttons("back_to_main"))

    elif data.startswith("action_placement_text:"):
        channel_id = data.split(":")[1]
        key = data.split(":")[2]
        value = redis.hget(f"Mohsen-PostBan-PlacementTextSettings-{chat_id}-{channel_id}", key)
        await redis_set_value(f"AddPlacementText-{chat_id}", channel_id)
        answer = answers["action_placement_text"].replace("key", key).replace("value", value)
        await message.message.edit(answer, reply_markup=inline_buttons("action_placement_text", key, variable=channel_id))

    elif data.startswith("action_delete_placement_text:"):
        channel_id = data.split(":")[1]
        key = data.split(":")[2]
        redis.hdel(f"Mohsen-PostBan-PlacementTextSettings-{chat_id}-{channel_id}", key)
        await app.answer_callback_query(message.id, answers["delete_paste_text"], show_alert=True)
        await message.message.edit(answers["placement_text"], reply_markup=inline_buttons("placement_text", chat_id, variable=channel_id))

    elif data.startswith("change_user_plan:"):
        user_id = data.split(":")[1]
        plan = data.split(":")[2]
        await redis_set_value(f"Plan-{user_id}", plan)
        await app.edit_message_reply_markup(chat_id, message.message.id, reply_markup=inline_buttons("user_plan", chat_id=user_id))

    elif data.startswith("action_force_join"):
        if await redis_is_on("ForceJoin"):
            await redis_set_value("ForceJoin", "off")
        else:
            await redis_set_value("ForceJoin", "on")

        await app.edit_message_reply_markup(chat_id, message.message.id, reply_markup=inline_buttons("admin_force_join"))

    elif data.startswith("add_force_join_channel"):
        await redis_set_value("AddForceJoinAction", "on")
        await message.message.delete()
        await app.send_message(chat_id, "ربات را در کانال ادمین کنید و سپس یوزرنیم کانال یا چت آیدی کانال را ارسال کنید و در خط پایین آن url دکمه را مشخص کنید !\n\nمثال : \n\n@test\nt.me/test", reply_markup=keyboard_buttons("back_to_main"))

    elif data.startswith("manage_force_join_channel:"):
        channel_id = data.split(":")[1]
        await app.edit_message_reply_markup(chat_id, message.message.id, reply_markup=inline_buttons("manage_force_join_channel", chat_id=channel_id))

    elif data.startswith("action_delete_force_join:"):
        channel_id = data.split(":")[1]
        redis.srem("Mohsen-PostBan-ForceJoinChannels", channel_id)
        await app.answer_callback_query(message.id, "کانال حذف شد !", show_alert=True)
        await app.edit_message_reply_markup(chat_id, message.message.id, reply_markup=inline_buttons("admin_force_join"))

    elif data.startswith("buy_subscription:"):
        plan = data.split(":")[1]
        price = plans[plan]["price"]
        card_number = await redis_get_value("Admin-CardNumber") or ""
        answer = answers["card_number"].replace("price", str(price)).replace("card", str(card_number))
        await message.message.edit(answer, reply_markup=inline_buttons("send_receipt"))

    elif data == "check_force_join_user":
        if await check_force_join(chat_id):
            await message.message.delete()
            await app.send_message(chat_id, answers["start"], reply_markup=keyboard_buttons("start"))
        else:
            await app.answer_callback_query(message.id, "هنوز عضو نشدید !", show_alert=True)

    elif data.startswith("send_post:"):
        channel_id = data.split(":")[1]
        pm_id = int(data.split(":")[2])
        check_pm = await app.get_messages(chat_id, pm_id)
        if check_pm.media_group_id:
            messages = await app.get_media_group(chat_id, pm_id)
            media_group = []
            for i, msg in enumerate(messages):
                media = msg.photo or msg.video
                caption = msg.caption
                if msg.photo:
                    media_group.append(InputMediaPhoto(media.file_id, caption=caption))
                elif msg.video:
                    media_group.append(InputMediaVideo(media.file_id, caption=caption))

            await app.send_media_group(channel_id, media=media_group)
        else:
            await app.copy_message(channel_id, chat_id, pm_id)

        await message.message.edit("✅ پیام مدنظر ارسال گردید.")

    elif data == "send_receipt":
        await redis_set_value(f"SendMessageToSupport-{chat_id}", "on")
        await message.message.delete()
        await app.send_message(chat_id, "فیش خود را ارسال کنید !", reply_markup=keyboard_buttons("back_to_main"))

    elif data == "cancel_send_post":
        await message.message.edit("❌ پیام مدنظر لغو گردید.")

    elif data == "back_to_force_join":
        await app.edit_message_reply_markup(chat_id, message.message.id, reply_markup=inline_buttons("admin_force_join"))

    elif data == "back_to_channels":
        await message.message.edit(answers["channels"], reply_markup=inline_buttons("channels", chat_id))


async def main():
    await app.start()
    await helper.start()
    info = await app.get_me()
    global bot_id, helper_id, bot_username
    bot_id = info.id
    bot_username = info.username
    helper_id = (await helper.get_me()).id
    print(green + f'>>> Bot PostBan is online !')
    print(red + '   >>> ' + yellow + f'First Name : {info.first_name}')
    print(red + '   >>> ' + yellow + f'User Id : {info.id}')
    print(red + '   >>> ' + yellow + f'UserName : {info.username}')
    print(green + '>>> Written By Mohsen Mesi !' + default)


if __name__ == '__main__':
    asyncio.get_event_loop().create_task(main())
    idle()
