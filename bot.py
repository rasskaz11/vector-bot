"""Interactive Telegram bot for Vector channel.

Run locally: python bot.py
Commands: /news, /tool, /engage, /post <text>, /help
"""

import asyncio
import logging
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

from src.config import Config
from src.content_engine import ContentEngine
from src.news_parser import NewsParser
from src.poster import TelegramPoster

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

config = Config()
poster = TelegramPoster(config)
engine = ContentEngine(config)
news_parser = NewsParser(config)

AUTHORIZED_USERS = []
if config.admin_telegram_id:
    AUTHORIZED_USERS.append(int(config.admin_telegram_id))


def is_authorized(user_id):
    if not AUTHORIZED_USERS:
        return True
    return user_id in AUTHORIZED_USERS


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
        '🚀 Привет! Я бот канала Vector.\n\n'
        'Я помогаю создавать посты про нейросети '
        'и публиковать их в канале.\n\n'
        'Команды:\n'
        '/news — пост из свежих новостей AI\n'
        '/tool — обзор AI-инструмента\n'
        '/engage — пост для обсуждения\n'
        '/post <текст> — опубликовать свой текст\n'
        '/help — все команды'
    )
    await update.message.reply_text(text)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        '📋 Все команды:\n\n'
        '/start — приветствие\n'
        '/news — сгенерировать пост из новостей RSS\n'
        '/tool — обзор случайного AI-инструмента\n'
        '/engage — вовлекающий пост для обсуждения\n'
        '/post <текст> — опубликовать свой текст в канал\n'
        '/status — статус бота\n'
        '/help — это сообщение'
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

    keyboard = [
        [
            InlineKeyboardButton('✅ Опубликовать', callback_data=f'post_news_{news["hash"]}'),
            InlineKeyboardButton('❌ Отмена', callback_data='cancel'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await msg.edit_text(
        f'📰 Нашёл новость!\n\n'
        f'<b>{news["title"][:80]}</b>\n\n'
        f'Предпросмотр:\n{preview}\n\n'
        f'Опубликовать?',
        parse_mode='HTML',
        reply_markup=reply_markup,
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

    keyboard = [
        [
            InlineKeyboardButton('✅ Опубликовать', callback_data='post_tool'),
            InlineKeyboardButton('❌ Отмена', callback_data='cancel'),
            InlineKeyboardButton('🔄 Другой', callback_data='retry_tool'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await msg.edit_text(
        f'🛠 Обзор инструмента:\n\n{preview}\n\n'
        f'Опубликовать?',
        reply_markup=reply_markup,
    )

    context.user_data['pending_post'] = post
    context.user_data['pending_image_tag'] = image_tag


async def engage_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    msg = await update.message.reply_text('💬 Генерирую пост для обсуждения...')

    post, image_tag = engine.generate_engagement_post()
    preview = post[:200] + '...' if len(post) > 200 else post

    keyboard = [
        [
            InlineKeyboardButton('✅ Опубликовать', callback_data='post_engage'),
            InlineKeyboardButton('❌ Отмена', callback_data='cancel'),
            InlineKeyboardButton('🔄 Другой', callback_data='retry_engage'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await msg.edit_text(
        f'💬 Пост для обсуждения:\n\n{preview}\n\n'
        f'Опубликовать?',
        reply_markup=reply_markup,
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

    keyboard = [
        [
            InlineKeyboardButton('✅ Опубликовать', callback_data='post_custom'),
            InlineKeyboardButton('❌ Отмена', callback_data='cancel'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        f'📝 Твой пост:\n\n{preview}\n\n'
        f'Опубликовать в канале?',
        reply_markup=reply_markup,
    )

    context.user_data['pending_post'] = text
    context.user_data['pending_image_tag'] = 'custom text'
    context.user_data['pending_is_custom'] = True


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
        else:
            await query.edit_message_text('❌ Ошибка.')
            return

        preview = post[:200] + '...' if len(post) > 200 else post
        keyboard = [
            [
                InlineKeyboardButton('✅ Опубликовать', callback_data=f'post_{post_type}'),
                InlineKeyboardButton('❌ Отмена', callback_data='cancel'),
                InlineKeyboardButton('🔄 Ещё', callback_data=f'retry_{post_type}'),
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            f'🔄 Новый вариант:\n\n{preview}\n\n'
            f'Опубликовать?',
            reply_markup=reply_markup,
        )

        context.user_data['pending_post'] = post
        context.user_data['pending_image_tag'] = image_tag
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


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.effective_user.id):
        return

    text = update.message.text
    if text and not text.startswith('/'):
        preview = text[:200] + '...' if len(text) > 200 else text
        keyboard = [
            [
                InlineKeyboardButton('✅ Опубликовать', callback_data='post_custom'),
                InlineKeyboardButton('❌ Отмена', callback_data='cancel'),
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            f'📝 Твой текст:\n\n{preview}\n\n'
            f'Опубликовать в канале?',
            reply_markup=reply_markup,
        )

        context.user_data['pending_post'] = text
        context.user_data['pending_image_tag'] = 'custom text'


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f'Update {update} caused error {context.error}')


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
    app.add_handler(CommandHandler('post', post_text_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.add_error_handler(error_handler)

    logger.info('Bot started. Press Ctrl+C to stop.')
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
