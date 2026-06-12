import json
import logging
import os
import random
import time
import threading
from datetime import datetime

logger = logging.getLogger(__name__)

SCHEDULE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'scheduled_posts.json')
MARATHON_CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'marathon_config.json')

MARATHON_TYPES = ['prompt', 'news', 'tool', 'fact', 'story', 'myth', 'engage']
PRIORITY_TYPES = ['prompt', 'news']
FILLER_TYPES = ['tool', 'fact', 'story', 'myth', 'engage']


class Scheduler:
    def __init__(self, poster):
        self.poster = poster
        self.posts = []
        self._lock = threading.Lock()
        self._running = False
        self._thread = None
        self._load()
        self._marathon_config = self._load_marathon_config()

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

    def add(self, hour, minute, post_type, text=None, day=None, month=None, image_tag=None):
        with self._lock:
            post = {
                'id': str(int(time.time() * 1000)),
                'hour': hour,
                'minute': minute,
                'type': post_type,
                'text': text,
            }
            if image_tag:
                post['image_tag'] = image_tag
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

    def set_marathon(self, hour, minute, posts_per_day=5):
        config = {
            'hour': hour,
            'minute': minute,
            'posts_per_day': posts_per_day,
            'last_run_date': None,
            'enabled': True,
        }
        self._marathon_config = config
        self._save_marathon_config()
        logger.info(f'Marathon configured: {hour:02d}:{minute:02d}, {posts_per_day} posts/day')
        return config

    def stop_marathon(self):
        if self._marathon_config:
            self._marathon_config['enabled'] = False
            self._save_marathon_config()
            logger.info('Marathon disabled')

    def get_marathon_config(self):
        return self._marathon_config

    def _load_marathon_config(self):
        try:
            if os.path.exists(MARATHON_CONFIG_FILE):
                with open(MARATHON_CONFIG_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f'Failed to load marathon config: {e}')
        return None

    def _save_marathon_config(self):
        os.makedirs(os.path.dirname(MARATHON_CONFIG_FILE), exist_ok=True)
        try:
            with open(MARATHON_CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._marathon_config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f'Failed to save marathon config: {e}')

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

            self._try_marathon_trigger(now)

            time.sleep(30)

    def _try_marathon_trigger(self, now):
        config = self._marathon_config
        if not config or not config.get('enabled'):
            return

        today = f'{now.tm_year}-{now.tm_mon:02d}-{now.tm_mday:02d}'
        if config.get('last_run_date') == today:
            return

        if config['hour'] == now.tm_hour and config['minute'] == now.tm_min:
            self._run_marathon_day(config)
            config['last_run_date'] = today
            self._save_marathon_config()

    def _run_marathon_day(self, config):
        count = config.get('posts_per_day', 5)
        logger.info(f'Running marathon: {count} posts')

        filler = list(FILLER_TYPES)
        random.shuffle(filler)

        types = list(PRIORITY_TYPES)
        for i in range(count - 2):
            types.append(filler[i % len(filler)])

        random.shuffle(types)

        spread = 600
        start_total = config['hour'] * 60 + config['minute']
        interval = max(180, spread // count)

        now = time.localtime()

        for i, ptype in enumerate(types):
            offset = interval * i
            h = (start_total + offset) // 60
            m = (start_total + offset) % 60
            if h >= 23:
                continue

            self.add(
                h, m, ptype,
                text=None, day=now.tm_mday, month=now.tm_mon,
            )

        logger.info(f'Scheduled {len(types)} marathon posts')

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
        elif post_type == 'prompt':
            content, image_tag = self._engine.generate_prompt_post()
            self.poster.send(content, image_tag)
        elif post_type == 'myth':
            content, image_tag = self._engine.generate_myth_post()
            self.poster.send(content, image_tag)
        elif post_type == 'saved':
            self.poster.send(text, post.get('image_tag'))
        elif post_type == 'custom' and text:
            self.poster.send(text, 'custom text')
        else:
            logger.warning(f'Unknown post type: {post_type}')
