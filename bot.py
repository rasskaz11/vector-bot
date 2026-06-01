"""Interactive Telegram bot for Vector channel.

Run locally: python bot.py
Commands: /news, /tool, /engage, /post <text>, /help
Deploy: Render web service (kept alive via health pings)
"""

import asyncio
import json
import logging
import sys
import os
import re
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(__file__))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

from src.config import Config
from src.content_engine import ContentEngine
from src.news_parser import NewsParser
from src.poster import TelegramPoster
from src.scheduler import Scheduler

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

config = Config()
poster = TelegramPoster(config)
engine = ContentEngine(config)
news_parser = NewsParser(config)
scheduler = Scheduler(poster)

AUTHORIZED_USERS = []
if config.admin_telegram_id:
    AUTHORIZED_USERS.append(int(config.admin_telegram_id))


def is_authorized(user_id):
    if not AUTHORIZED_USERS:
        return True
    return user_id in AUTHORIZED_USERS


DATE_RE = re.compile(r'^(\d{1,2})\.(\d{1,2})\s+(\d{1,2}):(\d{2})$')
TIME_RE = re.compile(r'^(\d{1,2}):(\d{2})$')


def parse_datetime_input(text):
    text = text.strip()
    m = DATE_RE.match(text)
    if m:
        day, month, hour, minute = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        return day, month, hour, minute
    m = TIME_RE.match(text)
    if m:
        hour, minute = int(m.group(1)), int(m.group(2))
        today = datetime.now()
        return today.day, today.month, hour, minute
    return None


TYPE_NAMES = {
    'news': 'новость',
    'tool': 'обзор инструмента',
    'engage': 'обсуждение',
    'custom': 'текст',
    'fact': 'интересный факт',
    'story': 'история из жизни',
    'myth': 'развенчание мифа',
}


def make_keyboard(post_type, news_hash=None):
    prefix = f'post_{post_type}'
    if news_hash:
        prefix = f'post_news_{news_hash}'

    buttons = [
        InlineKeyboardButton('✅ Опубликовать', callback_data=prefix),
        InlineKeyboardButton('📅 Запланировать', callback_data=f'schedule_{post_type}'),
        InlineKeyboardButton('❌ Отмена', callback_data='cancel'),
    ]
    if post_type in ('tool', 'engage', 'fact', 'story', 'myth'):
        buttons.append(InlineKeyboardButton('🔄 Обновить', callback_data=f'retry_{post_type}'))

    return InlineKeyboardMarkup([buttons])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f'User {user.id} (@{user.username}) started the bot')

    if not is_authorized(user.id):
        await update.message.reply_text(
            '❌ У тебя нет доступа к этому боту.\n'
            f'Твой Telegram ID: {user.id}\n'
            'Отправь этот ID админу, чтобы он добавил тебя.'
        )
        return

    text = (
        '\U0001f680 Привет! Я бот канала Vector.\n\n'
        'Я помогаю создавать посты про нейросети '
        'и публиковать их в канале.\n\n'
        'Команды:\n'
        '/news \u2014 новость из мира AI\n'
        '/tool \u2014 обзор редкой нейросети\n'
        '/fact \u2014 интересный факт\n'
        '/story \u2014 история из жизни\n'
        '/myth \u2014 развенчание мифа\n'
        '/engage \u2014 пост для обсуждения\n'
        '/post <текст> \u2014 свой текст\n'
        '/schedule \u2014 запланировать пост\n'
        '/scheduled \u2014 список запланированного\n'
        '/cancel <id> \u2014 отменить\n'
        '/help \u2014 все команды'
    )
    await update.message.reply_text(text)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        '\U0001f4cb Все команды:\n\n'
        '/start \u2014 приветствие\n'
        '/news \u2014 пост из свежих новостей AI\n'
        '/tool \u2014 обзор редкого AI-инструмента\n'
        '/fact \u2014 необычный факт об AI\n'
        '/story \u2014 реальная история применения AI\n'
        '/myth \u2014 развенчиваем мифы об AI\n'
        '/engage \u2014 пост для обсуждения\n'
        '/post <текст> \u2014 опубликовать свой текст\n'
        '/status \u2014 статус бота\n'
        '/schedule <время> <тип> \u2014 запланировать\n'
        '   /schedule 15:00 news\n'
        '   /schedule 18.04 10:30 tool\n'
        '/scheduled \u2014 список запланированных\n'
        '/cancel <id> \u2014 отменить пост\n\n'
        'Типы: news, tool, fact, story, myth, engage или свой текст'
    )
    await update.message.reply_text(text)


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    groq_status = '✅' if config.groq_api_key else '❌'
    pexels_status = '✅' if config.pexels_api_key else '❌'

    text = (
        f'📊 Статус бота:\n\n'
        f'🤖 Groq API: {groq_status}\n'
        f'🖼 Pexels API: {pexels_status}\n'
        f'📢 Канал: {config.channel_id}\n'
    )
    await update.message.reply_text(text)


async def news_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    msg = await update.message.reply_text('🔍 Ищу свежие новости...')

    news = news_parser.get_latest_news()
    if not news:
        await msg.edit_text('😕 Новостей пока нет. Попробуй /tool или /engage.')
        return

    post, image_tag = engine.generate_news_post(news)
    preview = post[:200] + '...' if len(post) > 200 else post

    await msg.edit_text(
        f'📰 Нашёл новость!\n\n'
        f'<b>{news["title"][:80]}</b>\n\n'
        f'{preview}\n\n'
        f'Что делаем?',
        parse_mode='HTML',
        reply_markup=make_keyboard('news', news['hash']),
    )

    context.user_data['pending_post'] = post
    context.user_data['pending_image_tag'] = image_tag
    context.user_data['pending_news'] = news


async def tool_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    msg = await update.message.reply_text('🛠 Генерирую обзор инструмента...')

    post, image_tag = engine.generate_tool_review()
    preview = post[:200] + '...' if len(post) > 200 else post

    await msg.edit_text(
        f'🛠 Обзор инструмента:\n\n{preview}\n\n'
        f'Что делаем?',
        reply_markup=make_keyboard('tool'),
    )

    context.user_data['pending_post'] = post
    context.user_data['pending_image_tag'] = image_tag


async def engage_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    msg = await update.message.reply_text('💬 Генерирую пост для обсуждения...')

    post, image_tag = engine.generate_engagement_post()
    preview = post[:200] + '...' if len(post) > 200 else post

    await msg.edit_text(
        f'💬 Пост для обсуждения:\n\n{preview}\n\n'
        f'Что делаем?',
        reply_markup=make_keyboard('engage'),
    )

    context.user_data['pending_post'] = post
    context.user_data['pending_image_tag'] = image_tag


async def fact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    msg = await update.message.reply_text('\U0001f4a1 Ищу интересный факт...')

    post, image_tag = engine.generate_fact_post()
    preview = post[:200] + '...' if len(post) > 200 else post

    await msg.edit_text(
        f'\U0001f4a1 Интересный факт:\n\n{preview}\n\n'
        f'Что делаем?',
        reply_markup=make_keyboard('fact'),
    )

    context.user_data['pending_post'] = post
    context.user_data['pending_image_tag'] = image_tag


async def story_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    msg = await update.message.reply_text('\U0001f4dc Ищу реальную историю...')

    post, image_tag = engine.generate_story_post()
    preview = post[:200] + '...' if len(post) > 200 else post

    await msg.edit_text(
        f'\U0001f4dc История из жизни:\n\n{preview}\n\n'
        f'Что делаем?',
        reply_markup=make_keyboard('story'),
    )

    context.user_data['pending_post'] = post
    context.user_data['pending_image_tag'] = image_tag


async def myth_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    msg = await update.message.reply_text('\U0001f3ad Развенчиваю миф...')

    post, image_tag = engine.generate_myth_post()
    preview = post[:200] + '...' if len(post) > 200 else post

    await msg.edit_text(
        f'\U0001f3ad Миф об AI:\n\n{preview}\n\n'
        f'Что делаем?',
        reply_markup=make_keyboard('myth'),
    )

    context.user_data['pending_post'] = post
    context.user_data['pending_image_tag'] = image_tag


async def post_text_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    text = update.message.text.replace('/post', '', 1).strip()
    if not text:
        await update.message.reply_text(
            '❌ Напиши текст после /post.\n'
            'Пример: /post Привет, мир! Это мой первый пост'
        )
        return

    preview = text[:200] + '...' if len(text) > 200 else text

    await update.message.reply_text(
        f'📝 Твой пост:\n\n{preview}\n\n'
        f'Что делаем?',
        reply_markup=make_keyboard('custom'),
    )

    context.user_data['pending_post'] = text
    context.user_data['pending_image_tag'] = 'custom text'


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == 'cancel':
        await query.edit_message_text('❌ Отменено.')
        context.user_data.clear()
        return

    if data.startswith('retry_'):
        post_type = data.replace('retry_', '')
        if post_type == 'tool':
            post, image_tag = engine.generate_tool_review()
        elif post_type == 'engage':
            post, image_tag = engine.generate_engagement_post()
        elif post_type == 'fact':
            post, image_tag = engine.generate_fact_post()
        elif post_type == 'story':
            post, image_tag = engine.generate_story_post()
        elif post_type == 'myth':
            post, image_tag = engine.generate_myth_post()
        else:
            await query.edit_message_text('❌ Ошибка.')
            return

        preview = post[:200] + '...' if len(post) > 200 else post
        await query.edit_message_text(
            f'🔄 Новый вариант:\n\n{preview}\n\n'
            f'Что делаем?',
            reply_markup=make_keyboard(post_type),
        )

        context.user_data['pending_post'] = post
        context.user_data['pending_image_tag'] = image_tag
        return

    if data.startswith('schedule_'):
        post_type = data.replace('schedule_', '')
        context.user_data['pending_schedule_type'] = post_type
        context.user_data['awaiting_schedule_time'] = True
        await query.edit_message_text(
            '🕐 Напиши дату и время.\n\n'
            'Форматы:\n'
            '• 15:00 — сегодня\n'
            '• 18.04 10:30 — 18 апреля в 10:30\n'
            '• 5.6 09:00 — 5 июня в 9 утра\n\n'
            'Или отправь /cancel'
        )
        return

    if data == 'post_custom':
        text = context.user_data.get('pending_post', '')
        image_tag = context.user_data.get('pending_image_tag', 'custom text')
        success = poster.send(text, image_tag)
        if success:
            await query.edit_message_text('✅ Пост опубликован в канале!')
        else:
            await query.edit_message_text('❌ Ошибка при публикации.')
        context.user_data.clear()
        return

    if data.startswith('post_'):
        post = context.user_data.get('pending_post', '')
        image_tag = context.user_data.get('pending_image_tag')
        news = context.user_data.get('pending_news')

        success = poster.send(post, image_tag)
        if success:
            if news:
                news_parser.mark_posted(news)
            await query.edit_message_text('✅ Пост опубликован в канале!')
        else:
            await query.edit_message_text('❌ Ошибка при публикации.')
        context.user_data.clear()
        return


async def schedule_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            '❌ Формат: /schedule <время> <тип>\n\n'
            'Примеры:\n'
            '/schedule 15:00 news — сегодня в 15:00\n'
            '/schedule 18.04 10:30 tool — 18 апреля\n'
            '/schedule 5.6 09:00 engage — 5 июня\n'
            '/schedule 15:00 Привет мир! — свой текст сегодня'
        )
        return

    parsed = parse_datetime_input(args[0])
    if not parsed:
        await update.message.reply_text(
            '❌ Формат: 15:00 или 18.04 10:30'
        )
        return

    day, month, hour, minute = parsed

    post_type = args[1]
    valid_types = {'news', 'tool', 'engage', 'fact', 'story', 'myth'}
    if post_type in valid_types:
        text = None
    else:
        post_type = 'custom'
        text = ' '.join(args[1:])

    post_id = scheduler.add(hour, minute, post_type, text, day, month)

    date_str = f'{day:02d}.{month:02d}' if day or month else 'сегодня'
    await update.message.reply_text(
        f'✅ Запланировано!\n'
        f'📅 {date_str} в {hour:02d}:{minute:02d}\n'
        f'📋 {TYPE_NAMES.get(post_type, post_type)}\n'
        f'🆔 ID: {post_id}'
    )


async def scheduled_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    posts = scheduler.list_scheduled()
    if not posts:
        await update.message.reply_text('📭 Нет запланированных постов.')
        return

    lines = ['📋 Запланированные посты:\n']
    for p in posts:
        ptype = TYPE_NAMES.get(p['type'], p['type'])
        day = p.get('day')
        month = p.get('month')
        date_str = f'{day:02d}.{month:02d} ' if day and month else ''
        extra = f' — {p["text"][:40]}' if p.get('text') else ''
        lines.append(f'• {date_str}{p["hour"]:02d}:{p["minute"]:02d} ({ptype}){extra}  /{p["id"]}')
    await update.message.reply_text('\n'.join(lines))


async def cancel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    args = context.args
    if not args:
        await update.message.reply_text('❌ Укажи ID поста.\n/scheduled — посмотреть ID')
        return

    if scheduler.remove(args[0]):
        await update.message.reply_text(f'✅ Пост {args[0]} отменён.')
    else:
        await update.message.reply_text(f'❌ Пост {args[0]} не найден.')


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    text = update.message.text

    if context.user_data.get('awaiting_schedule_time'):
        parsed = parse_datetime_input(text)
        if not parsed:
            await update.message.reply_text(
                '❌ Напиши дату и время в формате:\n'
                '• 15:00 — сегодня\n'
                '• 18.04 10:30 — с датой\n'
                'Или отправь /cancel'
            )
            return

        day, month, hour, minute = parsed
        post_type = context.user_data.get('pending_schedule_type', 'custom')
        text_override = None
        if post_type == 'custom':
            text_override = context.user_data.get('pending_post')

        post_id = scheduler.add(hour, minute, post_type, text_override, day, month)

        date_str = f'{day:02d}.{month:02d} ' if day or month else ''
        await update.message.reply_text(
            f'✅ Запланировано на {date_str}{hour:02d}:{minute:02d}!\n'
            f'📋 {TYPE_NAMES.get(post_type, post_type)}\n'
            f'🆔 ID: {post_id}'
        )

        context.user_data.clear()
        return

    if text and not text.startswith('/'):
        preview = text[:200] + '...' if len(text) > 200 else text

        await update.message.reply_text(
            f'📝 Твой текст:\n\n{preview}\n\n'
            f'Что делаем?',
            reply_markup=make_keyboard('custom'),
        )

        context.user_data['pending_post'] = text
        context.user_data['pending_image_tag'] = 'custom text'


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f'Update {update} caused error {context.error}')


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'status': 'ok'}).encode())

    def log_message(self, format, *args):
        logger.debug(f'Health check: {format % args}')


def run_health_server():
    port = int(os.environ.get('PORT', 8080))
    server = HTTPServer(('0.0.0.0', port), HealthHandler)
    logger.info(f'Health server on port {port}')
    server.serve_forever()


def main():
    if not config.telegram_token:
        logger.error('TELEGRAM_TOKEN not set!')
        sys.exit(1)

    app = Application.builder().token(config.telegram_token).build()

    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('help', help_command))
    app.add_handler(CommandHandler('status', status_command))
    app.add_handler(CommandHandler('news', news_command))
    app.add_handler(CommandHandler('tool', tool_command))
    app.add_handler(CommandHandler('engage', engage_command))
    app.add_handler(CommandHandler('fact', fact_command))
    app.add_handler(CommandHandler('story', story_command))
    app.add_handler(CommandHandler('myth', myth_command))
    app.add_handler(CommandHandler('post', post_text_command))
    app.add_handler(CommandHandler('schedule', schedule_command))
    app.add_handler(CommandHandler('scheduled', scheduled_command))
    app.add_handler(CommandHandler('cancel', cancel_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.add_error_handler(error_handler)

    threading.Thread(target=run_health_server, daemon=True).start()

    scheduler.start(engine, news_parser)
    logger.info('Bot started. Press Ctrl+C to stop.')
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
