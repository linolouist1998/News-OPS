import logging
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
from app.database import get_subscribers, claim_delivery, update_delivery_status
from app.worker import run

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)


def run_daily():
    today = datetime.now(ZoneInfo('Asia/Kolkata')).date()
    try:
        subscribers = get_subscribers()
    except Exception:
        logger.error('Unable to retrieve active subscriptions from PostgreSQL')
        return 1
    sent = skipped = failed = 0
    logger.info('Daily delivery: date=%s active=%s', today, len(subscribers))
    for email, source in subscribers:
        claimed = False
        try:
            state = claim_delivery(email, source, today)
            if state == 'sent':
                skipped += 1
                logger.info('Already sent today; skipping %s', source)
                continue
            if state != 'claimed':
                failed += 1
                logger.warning('Existing delivery requires review: %s (%s)', source, state)
                continue
            claimed = True
            run(email, source, delivery_date=today)
            update_delivery_status(email, source, today, 'sent')
            sent += 1
        except Exception as exc:
            failed += 1
            logger.error('Delivery attempt failed for %s (%s)', source, type(exc).__name__)
            if claimed:
                try:
                    update_delivery_status(email, source, today, 'needs_review')
                except Exception:
                    logger.error('Unable to update delivery status; review database')
    logger.info('Delivery summary: total=%s successful=%s skipped=%s failed=%s',
                len(subscribers), sent, skipped, failed)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(run_daily())
