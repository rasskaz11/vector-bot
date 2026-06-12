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
                        choices=['morning', 'afternoon', 'evening', 'prompt', 'fact', 'myth', 'intro', 'starter', 'marathon'])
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

    elif args.type == 'prompt':
        engine = ContentEngine(config)
        post, image_tag = engine.generate_prompt_post()
        poster.send(post, image_tag)

    elif args.type == 'evening':
        engine = ContentEngine(config)
        post, image_tag = engine.generate_fact_post()
        poster.send(post, image_tag)

    elif args.type == 'fact':
        engine = ContentEngine(config)
        post, image_tag = engine.generate_fact_post()
        poster.send(post, image_tag)

    elif args.type == 'myth':
        engine = ContentEngine(config)
        post, image_tag = engine.generate_myth_post()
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
            '🚀 Привет! Это Vector — канал про нейросети на понятном языке.\n\n'
            'Если ты думаешь, что AI — это сложно и не для тебя — оставайся, '
            'я всё объясню 🔥\n\n'
            'Здесь каждый день:\n'
            '🤖 Новости — без терминов и занудства\n'
            '🛠 Инструменты — что попробовать бесплатно\n'
            '💬 Обсуждения — делимся опытом\n\n'
            'Подписывайся, будет интересно 👇\n\n'
            '#Vector #AI #старт',
            'artificial intelligence future'
        ),
        (
            '🧠 Как объяснить нейросеть ребёнку? Очень просто.\n\n'
            'Покажи ему 100 фото кошек. Потом покажи новую — '
            'и он скажет: «это кошка». Всё.\n\n'
            'Нейросеть работает точно так же. Только она '
            'может просмотреть миллион примеров за секунду.\n\n'
            'И теперь представь, сколько всего она может научиться делать 🔥\n\n'
            '#AI #обучение #новичкам',
            'neural network brain'
        ),
        (
            '3 нейросети, которые работают без карты и регистрации. Серьёзно 🆓\n\n'
            '1️⃣ DeepSeek — отвечает на вопросы, пишет тексты, бесплатно\n'
            '   👉 chat.deepseek.com\n\n'
            '2️⃣ Leonardo AI — рисует что угодно по тексту\n'
            '   👉 leonardo.ai\n\n'
            '3️⃣ Suno — создаёт музыку за 10 секунд\n'
            '   👉 suno.com\n\n'
            'Никаких подписок, никаких карт. Просто зашёл и попробовал. '
            'Это ли не чудо? 🔥\n\n'
            '#AI #инструменты #бесплатно',
            'free technology'
        ),
        (
            'AI уже в твоём кармане. Просто ты не замечаешь 🤯\n\n'
            '📸 Google Фото — сам узнаёт лица на снимках\n'
            '🎵 Spotify — подбирает музыку под настроение\n'
            '🗣 Перевод в браузере — делает текст понятным за секунду\n'
            '📧 Gmail — дописывает предложения за тебя\n\n'
            'Нейросети уже вокруг. Вопрос не в том, «стоит ли разбираться», '
            'а в том, «когда ты начнёшь» 🚀\n\n'
            '#AI #факты',
            'technology everyday life'
        ),
        (
            'Давай честно: ты уже пробовал нейросети? 🤔\n\n'
            'Мне правда интересно, на каком этапе ты сейчас:\n\n'
            '1️⃣ ChatGPT — писал запросы\n'
            '2️⃣ Midjourney — рисовал картинки\n'
            '3️⃣ Suno — создавал музыку\n'
            '4️⃣ DeepSeek — бесплатный помощник\n'
            '5️⃣ Ничего не пробовал, но хочу\n\n'
            'Напиши номер в комментариях — обсудим 👇\n\n'
            '#AI #опрос #обсуждение',
            'discussion question'
        ),
        (
            'ChatGPT — это не магия. Это просто очень умный помощник, '
            'который всегда под рукой 🦾\n\n'
            'Что он умеет бесплатно:\n'
            '✅ Написать текст любой сложности\n'
            '✅ Объяснить тему так, что поймёт даже бабушка\n'
            '✅ Перевести и адаптировать под любую культуру\n'
            '✅ Сгенерировать 100 идей за минуту\n\n'
            'Попробуй: chatgpt.com\n'
            'Бесплатной версии хватает с головой 👀\n\n'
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
