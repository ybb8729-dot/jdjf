import logging
import os
from typing import Set

from telegram import Update
from telegram.ext import Application, ApplicationBuilder

from clubs import clubs_db, register_handlers as register_clubs_handlers
from clubs.farm_system import register_farm_handlers
from clubs.nations_system import register_nations_handlers
from games import register_handlers as register_games_handlers
from games.extra import register_extra_games
from games.tafkik import register_handlers as register_tafkik_handlers
from info import register_handlers as register_info_handlers
from info.identity_cmds import register_identity_handlers
from mentions import mentions_db, register_handlers as register_mentions_handlers
from protection import protection_db, register_handlers as register_protection_handlers
from ranks import ranks_db, register_handlers as register_ranks_handlers
from tiktok import register_handlers as register_tiktok_handlers
from youtube import register_handlers as register_youtube_handlers

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("YAMATO")

DEVELOPER_USERNAME = "@rvvvrvvv"
CHANNEL_URL = "https://t.me/jjjj_jv"


def _load_dev_ids() -> Set[int]:
    raw = os.getenv("DEV_IDS", "")
    devs: Set[int] = set()
    for part in raw.replace(";", ",").split(","):
        item = part.strip()
        if item.isdigit():
            devs.add(int(item))
    return devs


async def post_init(application: Application) -> None:
    """تهيئة الاتصالات بقاعدة البيانات PostgreSQL عند تشغيل البوت."""
    dev_ids = _load_dev_ids()
    if dev_ids:
        application.bot_data["dev_ids"] = dev_ids

    await ranks_db.connect()
    await protection_db.connect()
    await mentions_db.connect()
    await clubs_db.connect()
    logger.info("تم تشغيل بوت YAMATO وتهيئة قواعد البيانات بنجاح.")


async def post_shutdown(application: Application) -> None:
    """إغلاق الاتصالات بقاعدة البيانات عند إيقاف البوت."""
    await ranks_db.close()
    await protection_db.close()
    await mentions_db.close()
    await clubs_db.close()
    logger.info("تم إغلاق الاتصالات بقاعدة البيانات.")


def main() -> None:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("متغير البيئة BOT_TOKEN غير مضبوط على Railway.")

    application = (
        ApplicationBuilder()
        .token(token)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    # تسجيل المزرعة والألعاب والأندية أولاً ثم الحماية والرتب وباقي الأقسام لتجنب أي حجب
    register_farm_handlers(application)
    register_games_handlers(application)
    register_tafkik_handlers(application)
    register_extra_games(application)
    register_clubs_handlers(application)
    register_nations_handlers(application)
    register_protection_handlers(application)
    register_ranks_handlers(application)
    register_info_handlers(application)
    register_identity_handlers(application)
    register_mentions_handlers(application)
    register_tiktok_handlers(application)
    register_youtube_handlers(application)

    logger.info("جاري بدء تشغيل YAMATO...")
    application.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
