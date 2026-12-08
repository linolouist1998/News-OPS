import logging
import re
from datetime import datetime
from zoneinfo import ZoneInfo
from app.news_collector import collect_news, NEWS_SOURCES
from app.summarizer import summarize_news
from app.email_sender import send_email

logger = logging.getLogger(__name__)


def validate_input(recipient, source):
    recipient = recipient.strip()
    if len(recipient) > 254 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', recipient):
        raise ValueError('Invalid email address')
    if source not in NEWS_SOURCES:
        raise ValueError('Invalid news source')
    return recipient


def run(recipient, source='bbc_world', delivery_date=None):
    recipient = validate_input(recipient, source)
    logger.info('Collecting news: %s', source)
    articles = collect_news(source)
    logger.info('Summarizing %s articles', len(articles))
    summary = summarize_news(articles)
    today = delivery_date or datetime.now(ZoneInfo('Asia/Kolkata')).date()
    subject = f"News OPS | {NEWS_SOURCES[source]['name']} | {today:%d %B %Y}"
    send_email(subject, summary, recipient)
    logger.info('Email accepted by provider: %s', source)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    email = input('Enter your own test email: ').strip()
    keys = list(NEWS_SOURCES)
    for i, key in enumerate(keys, 1):
        print(f'{i}. {NEWS_SOURCES[key]["name"]}')
    while True:
        choice = input(f'Select source (1-{len(keys)}): ').strip()
        if choice.isascii() and choice.isdigit() and 1 <= int(choice) <= len(keys):
            break
        print('Invalid selection')
    run(email, keys[int(choice)-1])
