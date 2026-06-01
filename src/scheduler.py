import json
import logging
import os
import time
import threading

logger = logging.getLogger(__name__)

SCHEDULE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'scheduled_posts.json')


class Scheduler:
    def __init__(self, poster):
        self.poster = poster
        self.posts = []
        self._lock = threading.Lock()
        self._running = False
        self._thread = None
        self._load()

    def _load(self):
        if os.path.exists(SCHEDULE_FILE):
            try:
                with open(SCHEDULE_FILE, 'r', encoding='utf-8') as f:
                    self.posts = json.load(f)
            except Exception as e:
                logger.error(f'Failed to load schedule: {e}')
                self.posts = []

    def _save(self):
        os.makedirs(os.path.dirname(SCHEDULE_FILE), exist_ok=True)
        try:
            with open(SCHEDULE_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.posts, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f'Failed to save schedule: {e}')

    def add(self, hour, minute, post_type, text=None, day=None, month=None):
        with self._lock:
            post = {
                'id': str(int(time.time() * 1000)),
                'hour': hour,
                'minute': minute,
                'type': post_type,
                'text': text,
            }
            if day is not None and month is not None:
                post['day'] = day
                post['month'] = month
            self.posts.append(post)
            self.posts.sort(key=lambda p: (
                p.get('month', 99),
                p.get('day', 99),
                p['hour'],
                p['minute'],
            ))
            self._save()
        return post['id']

    def remove(self, post_id):
        with self._lock:
            before = len(self.posts)
            self.posts = [p for p in self.posts if p['id'] != post_id]
            if len(self.posts) < before:
                self._save()
                return True
            return False

    def list_scheduled(self):
        with self._lock:
            return list(self.posts)

    def start(self, engine, news_parser):
        self._running = True
        self._engine = engine
        self._news_parser = news_parser
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        logger.info('Scheduler started')

    def stop(self):
        self._running = False

    def _is_due(self, post, now):
        post_hour = post['hour']
        post_min = post['minute']
        post_day = post.get('day')
        post_month = post.get('month')

        if post_month is not None and post_day is not None:
            if post_month != now.tm_mon or post_day != now.tm_mday:
                return False

        post_total = post_hour * 60 + post_min
        now_total = now.tm_hour * 60 + now.tm_min
        return post_total <= now_total

    def _run(self):
        previous_check = None
        while self._running:
            now = time.localtime()
            current_minutes = now.tm_hour * 60 + now.tm_min

            if previous_check == current_minutes:
                time.sleep(30)
                continue
            previous_check = current_minutes

            with self._lock:
                due = [p for p in self.posts if self._is_due(p, now)]
                for post in due:
                    self.posts.remove(post)
                if due:
                    self._save()
            for post in due:
                try:
                    self._execute(post)
                except Exception as e:
                    logger.error(f'Failed to execute scheduled post {post["id"]}: {e}')
            time.sleep(30)

    def _execute(self, post):
        logger.info(f'Executing scheduled post {post["id"]} ({post["type"]})')
        post_type = post['type']
        text = post.get('text')

        if post_type == 'news':
            news = self._news_parser.get_latest_news()
            if news:
                content, image_tag = self._engine.generate_news_post(news)
                self.poster.send(content, image_tag)
                self._news_parser.mark_posted(news)
            else:
                logger.warning('No news for scheduled post')
        elif post_type == 'tool':
            content, image_tag = self._engine.generate_tool_review()
            self.poster.send(content, image_tag)
        elif post_type == 'engage':
            content, image_tag = self._engine.generate_engagement_post()
            self.poster.send(content, image_tag)
        elif post_type == 'fact':
            content, image_tag = self._engine.generate_fact_post()
            self.poster.send(content, image_tag)
        elif post_type == 'story':
            content, image_tag = self._engine.generate_story_post()
            self.poster.send(content, image_tag)
        elif post_type == 'myth':
            content, image_tag = self._engine.generate_myth_post()
            self.poster.send(content, image_tag)
        elif post_type == 'custom' and text:
            self.poster.send(text, 'custom text')
        else:
            logger.warning(f'Unknown post type: {post_type}')
