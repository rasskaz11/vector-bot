import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.news_parser import NewsParser
from src.content_engine import ContentEngine
from src.poster import TelegramPoster
from src.config import Config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--type', required=True, choices=['morning', 'afternoon', 'evening', 'intro'])
    args = parser.parse_args()

    config = Config()
    poster = TelegramPoster(config)

    if args.type == 'intro':
        post, image_tag = _intro_post()
        poster.send(post, image_tag)
        return

    if args.type == 'morning':
        news_parser = NewsParser(config)
        news = news_parser.get_latest_news()
        if news:
            engine = ContentEngine(config)
            post, image_tag = engine.generate_news_post(news)
            if poster.send(post, image_tag):
                news_parser.mark_posted(news)
        else:
            engine = ContentEngine(config)
            post, image_tag = engine.generate_fallback_post('morning')
            poster.send(post, image_tag)

    elif args.type == 'afternoon':
        engine = ContentEngine(config)
        post, image_tag = engine.generate_tool_review()
        poster.send(post, image_tag)

    elif args.type == 'evening':
        engine = ContentEngine(config)
        post, image_tag = engine.generate_engagement_post()
        poster.send(post, image_tag)


def _intro_post():
    text = (
        '🚀 Привет! Это Vector.\n\n'
        'Канал про нейросети для тех, кто ничего в них не понимает.\n\n'
        'Что тут будет:\n'
        '🤖 Новости — простыми словами\n'
        '🛠 Инструменты — что попробовать бесплатно\n'
        '💬 Обсуждения — делимся опытом\n\n'
        'Коротко, понятно, без зауми.\n'
        'Подписывайся, чтобы разобраться в AI 👇\n\n'
        '#Vector #AI #старт'
    )
    return text, 'artificial intelligence future'


if __name__ == '__main__':
    main()
