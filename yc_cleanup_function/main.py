import os
import logging
from contextlib import closing

import psycopg2


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_db_connection():
    """
    Берём те же параметры БД, что и в Django:
    DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
    Все они будут заданы в переменных окружения функции.
    """
    return psycopg2.connect(
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", 6432)),
        sslmode="require",  # для Managed PostgreSQL лучше всегда через TLS
    )


def handler(event, context):
    """
    Главный обработчик Cloud Function.
    Яндекс вызовет эту функцию каждые 15 минут по таймеру.
    """
    logger.info("Cleanup function started")

    deleted_ids = []

    try:
        with closing(get_db_connection()) as conn:
            with conn, conn.cursor() as cur:
                cur.execute(
                    """
                    DELETE FROM tickets_booking
                    WHERE is_confirmed = FALSE
                      AND expires_at < NOW()
                    RETURNING id
                    """
                )
                rows = cur.fetchall()
                deleted_ids = [row[0] for row in rows]

        deleted_count = len(deleted_ids)

        if deleted_count == 0:
            logger.info("No expired bookings to delete")
        else:
            logger.info(
                "Deleted %s expired bookings: %s",
                deleted_count,
                deleted_ids[:50],  # не спамим лог огромным списком
            )
            if deleted_count > 100:
                logger.warning(
                    "High number of expired bookings deleted: %s",
                    deleted_count,
                )

        return {
            "status": "ok",
            "deleted_count": deleted_count,
        }

    except Exception as e:
        logger.exception("Cleanup failed: %s", e)
        # Cloud Functions увидит ошибку и покажет её в логах
        return {
            "status": "error",
            "error": str(e),
        }
