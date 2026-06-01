import feedparser
import hashlib
import json
import os
import re

class NewsParser:
    def __init__(self, config):
        self.config = config
        self.cache_file = os.path.join(config.data_dir, 'posted_news.json')
        self._ensure_cache()

    def _ensure_cache(self):
        if not os.path.exists(self.cache_file):
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump([], f)

    def _load_cache(self):
        with open(self.cache_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_cache(self, cache):
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)

    def _title_hash(self, title):
        return hashlib.md5(title.encode('utf-8')).hexdigest()

    def _is_posted(self, title_hash):
        cache = self._load_cache()
        return title_hash in cache

    def get_latest_news(self):
        all_entries = []
        for feed_url in self.config.rss_feeds:
            try:
                feed = feedparser.parse(feed_url)
                for entry in feed.entries[:5]:
                    title = entry.get('title', '')
                    link = entry.get('link', '')
                    summary = entry.get('summary', entry.get('description', ''))
                    summary = re.sub(r'<[^>]+>', '', summary)
                    summary = summary[:500]

                    if not self._is_posted(self._title_hash(title)):
                        all_entries.append({
                            'title': title,
                            'link': link,
                            'summary': summary,
                            'source': feed_url,
                            'hash': self._title_hash(title),
                        })
            except Exception as e:
                print(f'Error parsing {feed_url}: {e}')
                continue

        if not all_entries:
            return None

        all_entries.sort(key=lambda x: x['hash'])
        return all_entries[0]

    def mark_posted(self, news_item):
        cache = self._load_cache()
        cache.append(news_item['hash'])
        if len(cache) > 500:
            cache = cache[-500:]
        self._save_cache(cache)
