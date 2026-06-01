import argparse
import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

from src.news_parser import NewsParser
from src.content_engine import ContentEngine
from src.poster import TelegramPoster
from src.config import Config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--type', required=True,
                        choices=['morning', 'afternoon', 'evening', 'intro', 'starter', 'marathon'])
    parser.add_argument('--index', type=int, default=0)
    args = parser.parse_args()

    config = Config()
    poster = TelegramPoster(config)

    if args.type == 'intro':
        post, image_tag = _intro_post()
        poster.send(post, image_tag)
        return

    if args.type == 'starter':
        posts = _starter_posts()
        if 0 <= args.index < len(posts):
            text, image_tag = posts[args.index]
            poster.send(text, image_tag)
        return

    if args.type == 'marathon':
        _marathon(poster, config, args.index)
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


def _starter_posts():
    return [
        (
            '🚀 Привет! Это Vector.\n\n'
            'Тут мы разбираемся в нейросетях простым языком.\n'
            'Никакой зауми — только понятные объяснения.\n\n'
            'Каждый день:\n'
            '🤖 Новости — без сложных терминов\n'
            '🛠 Инструменты — что попробовать бесплатно\n'
            '💬 Обсуждения — делимся опытом\n\n'
            'Подписывайся — будет интересно 🔥\n\n'
            '#Vector #AI #старт',
            'artificial intelligence future'
        ),
        (
            '🧠 Что такое нейросеть простыми словами?\n\n'
            'Представь: ты показываешь ребёнку 100 фото кошек.\n'
            'Потом он видит новую — и говорит «это кошка».\n\n'
            'Нейросеть работает так же.\n'
            'Только она может перебрать миллион примеров за секунду.\n\n'
            'Всё просто 🤝\n\n'
            '#AI #обучение #новичкам',
            'neural network brain'
        ),
        (
            '🆓 3 нейросети, которые можно попробовать бесплатно:\n\n'
            '1️⃣ DeepSeek — отвечает на вопросы, пишет тексты\n'
            '   👉 chat.deepseek.com\n\n'
            '2️⃣ Leonardo AI — рисует картинки по описанию\n'
            '   👉 leonardo.ai\n\n'
            '3️⃣ Suno — создаёт музыку из текста\n'
            '   👉 suno.com\n\n'
            'Никакой карты — просто зашёл и пользуешься 🔥\n\n'
            '#AI #инструменты #бесплатно',
            'free technology'
        ),
        (
            '🤖 Ты уже пользуешься AI, даже не замечая:\n\n'
            '📸 Google Фото — сам распознаёт лица\n'
            '🎵 Spotify — подбирает музыку под твой вкус\n'
            '🗣 Перевод в браузере — работает на нейросетях\n'
            '📧 Автоответы в Gmail — тоже AI\n\n'
            'Нейросети уже вокруг нас. Пора разобраться! 👇\n\n'
            '#AI #факты',
            'technology everyday life'
        ),
        (
            '💬 Опрос для новичков:\n\n'
            'Какую нейросеть хочешь попробовать в первую очередь?\n\n'
            '1️⃣ ChatGPT — универсальный помощник\n'
            '2️⃣ Midjourney — генератор картинок\n'
            '3️⃣ Suno — создание музыки\n'
            '4️⃣ DeepSeek — бесплатный аналог GPT\n'
            '5️⃣ Другое (напишу в комментариях)\n\n'
            'Пиши номер в комментариях! 👇\n\n'
            '#AI #опрос #обсуждение',
            'discussion question'
        ),
        (
            '🔥 Что умеет ChatGPT бесплатно?\n\n'
            'ChatGPT — самая популярная нейросеть в мире.\n'
            'Вот что она может:\n\n'
            '✅ Написать пост или письмо\n'
            '✅ Объяснить сложное простыми словами\n'
            '✅ Перевести текст на любой язык\n'
            '✅ Придумать идеи для контента\n\n'
            'Попробуй: chatgpt.com\n'
            'Бесплатной версии хватает за глаза 👀\n\n'
            '#AI #ChatGPT #инструменты',
            'chatgpt artificial intelligence'
        ),
    ]


def _marathon(poster, config, start_index=0):
    posts = _starter_posts()
    total = len(posts)

    for i in range(start_index, total):
        if i > start_index:
            print(f'⏳ Жду 2 часа перед постом {i+1}...')
            time.sleep(7200)
        text, image_tag = posts[i]
        print(f'📝 Пост {i+1}/{total}...')
        poster.send(text, image_tag)
        print(f'✅ Пост {i+1} отправлен')

    print(f'🎉 Готово! Опубликовано постов: {total - start_index}')


if __name__ == '__main__':
    main()
