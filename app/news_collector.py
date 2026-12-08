import feedparser
import requests
from bs4 import BeautifulSoup

NEWS_SOURCES = {
    'bbc_world': {'name': 'BBC World News', 'url': 'https://feeds.bbci.co.uk/news/world/rss.xml'},
    'bbc_technology': {'name': 'BBC Technology', 'url': 'https://feeds.bbci.co.uk/news/technology/rss.xml'},
    'bbc_business': {'name': 'BBC Business', 'url': 'https://feeds.bbci.co.uk/news/business/rss.xml'},
    'guardian_world': {'name': 'The Guardian', 'url': 'https://www.theguardian.com/world/rss'},
}


class UpstreamError(RuntimeError):
    pass


def clean_html(content):
    soup = BeautifulSoup(content or '', 'html.parser')
    for tag in soup(['script', 'style']):
        tag.decompose()
    for link in soup.find_all('a'):
        if link.get_text(strip=True).lower().startswith('continue reading'):
            link.decompose()
    return soup.get_text(separator=' ', strip=True)


def collect_news(source='bbc_world'):
    if source not in NEWS_SOURCES:
        raise ValueError('Invalid news source')
    selected = NEWS_SOURCES[source]
    try:
        response = requests.get(selected['url'], timeout=(5, 30))
        response.raise_for_status()
    except requests.RequestException:
        raise UpstreamError(f'RSS request failed for {source}') from None
    feed = feedparser.parse(response.content)
    articles = []
    seen = set()
    for entry in feed.entries:
        title = clean_html(entry.get('title', ''))
        link = entry.get('link', '')
        if not title or not link.startswith(('https://', 'http://')) or link in seen:
            continue
        seen.add(link)
        articles.append({'source': selected['name'], 'title': title,
                         'description': clean_html(entry.get('summary', '')),
                         'published': entry.get('published', ''), 'link': link})
        if len(articles) == 5:
            break
    if not articles:
        raise UpstreamError(f'No usable articles found for {source}')
    return articles
