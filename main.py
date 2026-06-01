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
    parser.add_argument('--type', required=True, choices=['morning', 'afternoon', 'evening'])
    args = parser.parse_args()

    config = Config()
    poster = TelegramPoster(config)

    if args.type == 'morning':
        news_parser = NewsParser(config)
        news = news_parser.get_latest_news()
        if news:
            engine = ContentEngine(config)
            post = engine.generate_news_post(news)
            if poster.send(post):
                news_parser.mark_posted(news)
        else:
            engine = ContentEngine(config)
            post = engine.generate_fallback_post('morning')
            poster.send(post)

    elif args.type == 'afternoon':
        engine = ContentEngine(config)
        post = engine.generate_tool_review()
        poster.send(post)

    elif args.type == 'evening':
        engine = ContentEngine(config)
        post = engine.generate_engagement_post()
        poster.send(post)


if __name__ == '__main__':
    main()
