import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup

from scripts import frontier, public_articles

SOURCE = dict(id='lab', name='Example Lab', kind='lab', topic='ai',
              url='https://example.org/feed', fetch_article=True)
DAY = dt.date(2026, 11, 10)
TEXT = 'Researchers published the evaluation results and compared several models on the same dataset. '


def html(markup):
    return BeautifulSoup(markup, 'html.parser')


class PublicArticles(unittest.TestCase):
    def test_short_feed_retries_failures_and_skips_known_and_old_articles(self):
        items = ''.join(
            f'<item><title>{slug}</title><link>https://example.org/{slug}</link>'
            f'<pubDate>{date} 12:00:00 GMT</pubDate></item>'
            for slug, date in [('old', '01 Nov 2026'), ('known', '09 Nov 2026'),
                               ('retry', '09 Nov 2026'), ('new', '10 Nov 2026')])
        xml = f'<rss version="2.0"><channel>{items}</channel></rss>'.encode()
        with tempfile.TemporaryDirectory() as root, patch.object(frontier, 'ROOT', Path(root)), \
             patch.object(frontier, 'SOURCES', [SOURCE]), patch.object(frontier, 'request') as get, \
             patch.object(public_articles.PublicPages, 'read') as read:
            get.return_value.content = xml
            page = f'<article><nav><p>Menu</p></nav><p>{TEXT * 10}</p></article>'
            read.side_effect = [ValueError('busy'), html(page), html(page)]
            known = ['https://example.org/known']
            rows, stats = frontier.collect(date=DAY, known_urls=known)
            self.assertEqual(stats['lab']['deferred'], 1)
            self.assertEqual(rows[0]['title'], 'new')
            self.assertEqual(rows[0]['basis'], 'article')
            self.assertEqual(rows[0]['text'], (TEXT * 10)[:600])
            retry, _ = frontier.collect(date=DAY, known_urls=known)
            self.assertEqual([row['title'] for row in retry], ['retry'])
            self.assertEqual(read.call_count, 3)
            self.assertEqual(len(frontier.records()), 2)

    def test_origin_and_robots_checked_before_article_request(self):
        pages = public_articles.PublicPages('example.org')
        with patch.object(pages, '_get', return_value='User-agent: *\nDisallow: /private') as get:
            for url in ('https://elsewhere.test/a', 'http://example.org/a', 'https://example.org/private'):
                with self.assertRaises(ValueError):
                    pages.read(url)
            get.assert_called_once_with('https://example.org/robots.txt', robots=True)

    def test_index_urls_and_reporting_dates(self):
        for fmt, markup, suffix in [
            ('anthropic', '<main><article data-listing-row="1"><h3><a href="/research/test">Launch</a></h3>'
             '<time>Nov 9, 2026</time></article></main>', '/research/test'),
            ('grok', '<article><h2>Launch</h2><a href="/news/post">Read</a>'
             '<time datetime="2026-11-09"></time></article>', '/news/post'),
            ('deepseek', f'<article><h2 id="date-2026-11-09"></h2><h3>Launch</h3><p>{TEXT}</p>'
             '<h2 id="date-2026-11-08"></h2><p>Older post</p></article>', '/feed#date-2026-11-09'),
        ]:
            with self.subTest(fmt=fmt):
                entries = public_articles.index_entries(dict(SOURCE, format=fmt), html(markup), frontier.TZ)
                self.assertEqual(len(entries), 1)
                self.assertEqual(entries[0]['link'], 'https://example.org' + suffix)
                self.assertEqual(entries[0]['published_parsed'][:4], (2026, 11, 9, 8))
                self.assertNotIn('Older post', entries[0]['summary'])

    def test_ai_story_identifies_section_source_and_basis(self):
        row = dict(source='lab', url='https://example.org/new', title='Launch', text=TEXT,
                   basis='article', published='2026-11-09T18:00:00+00:00')
        story = dict(source_index=0, summary='Example Lab released a model.', significance='It runs locally.',
                     tags=['Models'], section='releases')
        with patch.object(frontier, 'SOURCES', [SOURCE]), \
             patch.object(frontier, 'model_json', side_effect=[{'indices': [0]}, {'stories': [story]}]):
            body = frontier.curate_topic('ai', '# AI', {row['url']: row}, 5)
            self.assertIn('Section: Model releases & product updates', body)
            self.assertIn('Official source · Based on article excerpt.', body)
            self.assertEqual(frontier.briefing_source(body), row['url'])
            self.assertEqual(frontier.curate_topic('ai', body, {row['url']: row}, 5), body)
