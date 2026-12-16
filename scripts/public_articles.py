"""Read dated publisher indexes and short excerpts from opted-in public pages."""
import datetime as dt
import re
import time
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

AGENT = 'WeeklyFrontier/1.0 (+https://weekly-frontier.cyborgoat.com/)'
MAX_ARTICLES = 12
MAX_EXCERPT = 600


class PublicPages:
    """Share robots rules and pacing across sections of the same publisher."""
    def __init__(self, origin):
        self.origin = origin
        self.delay = 1
        self.next_request = 0
        self.rules = None
        self.paused = False

    def _get(self, url, robots=False):
        if self.paused:
            raise ValueError('Publisher unavailable for this run')
        time.sleep(max(0, self.next_request - time.monotonic()))
        with requests.get(url, headers={'User-Agent': AGENT}, allow_redirects=False,
                          timeout=(5, 15), stream=True) as response:
            self.next_request = time.monotonic() + self.delay
            if robots and response.status_code in (404, 410):
                return ''
            if response.status_code in (401, 403, 429, 503):
                self.paused = True
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError(f'Unexpected publisher status {response.status_code}')
            if not robots and 'text/html' not in response.headers.get('Content-Type', '').lower():
                raise ValueError('Expected an HTML page')
            body = bytearray()
            for chunk in response.iter_content(65536):
                body.extend(chunk)
                if len(body) > 4_000_000:
                    raise ValueError('Publisher page too large')
            return body.decode('utf-8', errors='replace')

    def read(self, url):
        parts = urlsplit(url)
        if parts.scheme != 'https' or parts.netloc != self.origin or parts.username is not None:
            raise ValueError('Article outside configured HTTPS origin')
        if self.rules is None:
            rules = RobotFileParser()
            try:
                rules.parse(self._get(f'https://{self.origin}/robots.txt', robots=True).splitlines())
            except (requests.RequestException, ValueError):
                self.paused = True
                raise
            self.rules = rules
            rate = rules.request_rate(AGENT)
            self.delay = max(1, rules.crawl_delay(AGENT) or 0, rate.seconds / rate.requests if rate and rate.requests else 0)
            self.next_request = time.monotonic() + self.delay
        if not self.rules.can_fetch(AGENT, url):
            raise ValueError('Disallowed by robots.txt')
        return BeautifulSoup(self._get(url), 'html.parser')


def clean(node):
    return ' '.join(node.get_text(' ', strip=True).replace('\u200b', '').split()) if node else ''


def article_excerpt(page):
    for node in page.select('nav, aside, footer, header, script, style, form, [hidden]'):
        node.decompose()
    body = (page.select_one('.blog-content, .text-rich-text--article, .prose')
            or page.select_one('article') or page.select_one('main'))
    if body:
        text = ' '.join(t for t in map(clean, body.select('p')) if len(t) >= 40)
        if len(text) > 80:
            return text[:MAX_EXCERPT]
    description = page.select_one('meta[name="description"][content], meta[property="og:description"][content]')
    return description['content'].strip()[:MAX_EXCERPT] if description else ''


def listing_rows(page):
    for row in page.select('main [data-listing-row]'):
        heading = row.select_one('h3')
        link = heading and (heading.find_parent('a') or heading.select_one('a'))
        stamp = row.select_one('time')
        if link and stamp:
            yield link.get('href'), clean(heading), clean(stamp), clean(row.select_one('a p'))


def grok_rows(page):
    for row in page.select('article, li'):
        link = row.select_one('a[href^="/news/"]')
        stamp = row.select_one('time[datetime]')
        title = row.select_one('h2, a[data-track="news.previous"] > span:nth-of-type(2)')
        if link and stamp and title:
            yield link['href'], clean(title), stamp['datetime'], ''


def deepseek_rows(page):
    # The change log has one permanent anchor per day, all on the same page.
    for heading in page.select('article h2[id^="date-"]'):
        title = heading.find_next_sibling()
        if not title or title.name != 'h3':
            continue
        parts = []
        for node in title.find_next_siblings():
            if node.name == 'h2':
                break
            if node.name in ('p', 'ul', 'ol'):
                parts.append(clean(node))
        yield '#' + heading['id'], clean(title), heading['id'][5:], ' '.join(parts)


def index_entries(source, page, timezone):
    reader = {'anthropic': listing_rows, 'grok': grok_rows, 'deepseek': deepseek_rows}[source['format']]
    entries = []
    for href, title, stamp, excerpt in reader(page):
        if not href or not title:
            continue
        try:
            day = dt.datetime.strptime(stamp, '%Y-%m-%d' if re.match(r'^\d{4}-', stamp) else '%b %d, %Y')
        except ValueError:
            continue
        entries.append(dict(link=urljoin(source['url'], href), title=title,
                            published_parsed=day.replace(tzinfo=timezone).utctimetuple(),
                            summary=excerpt[:MAX_EXCERPT]))
    if not entries:
        raise ValueError('No dated articles found on publisher index')
    return entries
