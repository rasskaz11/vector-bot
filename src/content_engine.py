import requests
import json
import os
import random

class ContentEngine:
    def __init__(self, config):
        self.config = config
        self.tools_file = os.path.join(config.data_dir, 'used_tools.json')
        self.engagement_file = os.path.join(config.data_dir, 'used_engagement.json')
        self._ensure_files()

    def _ensure_files(self):
        for fp in [self.tools_file, self.engagement_file]:
            if not os.path.exists(fp):
                with open(fp, 'w', encoding='utf-8') as f:
                    json.dump([], f)

    def _load_json(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_json(self, path, data):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _call_groq(self, system_prompt, user_prompt):
        if not self.config.groq_api_key:
            return None
        headers = {
            'Authorization': f'Bearer {self.config.groq_api_key}',
            'Content-Type': 'application/json',
        }
        payload = {
            'model': self.config.groq_model,
            'messages': [
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
            'max_tokens': 600,
            'temperature': 0.8,
        }
        try:
            resp = requests.post(
                self.config.groq_api_url,
                headers=headers,
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()['choices'][0]['message']['content'].strip()
        except Exception as e:
            print(f'Groq API error: {e}')
            return None

    def generate_news_post(self, news_item):
        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI. '
            'Аудитория — русскоязычные пользователи. '
            'Стиль: полезный, живой, без зауми. Используй 1-2 эмодзи.'
        )
        user_prompt = (
            f'Напиши пост для Telegram на основе новости ниже.\n'
            f'Формат:\n'
            f'- Заголовок до 50 символов\n'
            f'- 2-4 предложения сути\n'
            f'- Вывод или почему это важно\n'
            f'- Хештеги: #AI #новости\n\n'
            f'Новость: {news_item["title"]}\n\n{news_item["summary"]}'
        )
        post = self._call_groq(system_prompt, user_prompt)
        if post:
            return post + f'\n\n🔗 {news_item["link"]}'
        return self._fallback_news_post(news_item)

    def _fallback_news_post(self, news_item):
        return (
            f'🤖 {news_item["title"][:50]}\n\n'
            f'{news_item["summary"][:200]}\n\n'
            f'💡 Подробнее по ссылке\n\n'
            f'#AI #новости\n\n'
            f'🔗 {news_item["link"]}'
        )

    def _get_ai_tools(self):
        return [
            {'name': 'ChatGPT', 'desc': 'текст, код, анализ', 'url': 'https://chatgpt.com'},
            {'name': 'Claude', 'desc': 'анализ документов, длинные тексты', 'url': 'https://claude.ai'},
            {'name': 'ElevenLabs', 'desc': 'озвучка текста голосами', 'url': 'https://elevenlabs.io'},
            {'name': 'Runway', 'desc': 'генерация и монтаж видео', 'url': 'https://runwayml.com'},
            {'name': 'Perplexity', 'desc': 'AI-поисковик с источниками', 'url': 'https://perplexity.ai'},
            {'name': 'Stable Diffusion', 'desc': 'бесплатная генерация картинок', 'url': 'https://stability.ai'},
            {'name': 'Gamma', 'desc': 'презентации за минуты', 'url': 'https://gamma.app'},
            {'name': 'Suno', 'desc': 'генерация музыки по тексту', 'url': 'https://suno.com'},
            {'name': 'Leonardo AI', 'desc': 'генерация картинок (бесплатно)', 'url': 'https://leonardo.ai'},
            {'name': 'DeepSeek', 'desc': 'бесплатный аналог GPT', 'url': 'https://chat.deepseek.com'},
            {'name': 'YandexGPT', 'desc': 'российская нейросеть от Яндекса', 'url': 'https://yandex.cloud'},
            {'name': 'GigaChat', 'desc': 'нейросеть от Сбера', 'url': 'https://gigachat.ai'},
            {'name': 'Notion AI', 'desc': 'AI-ассистент для заметок', 'url': 'https://notion.so'},
            {'name': 'GitHub Copilot', 'desc': 'AI для кода', 'url': 'https://github.com/features/copilot'},
            {'name': 'Midjourney', 'desc': 'генерация изображений', 'url': 'https://midjourney.com'},
        ]

    def _get_engagement_topics(self):
        return [
            'Какую нейросеть вы используете чаще всего?',
            'Какая профессия исчезнет из-за AI первой?',
            'Сколько вы готовы платить за AI-сервис в месяц?',
            'Какой AI-инструмент вас разочаровал?',
            'Чего вы боитесь в развитии AI?',
            'Какую задачу хотите делегировать нейросети?',
            'Какой AI-сервис лучше всего помог в работе?',
            'Что будет, когда AI научится делать всё?',
            'Какую нейросеть стоит попробовать новичку?',
            'Что AI никогда не заменит в человеке?',
        ]

    def generate_tool_review(self):
        used = self._load_json(self.tools_file)
        tools = [t for t in self._get_ai_tools() if t['name'] not in used]

        if not tools:
            used.clear()
            tools = self._get_ai_tools()

        tool = random.choice(tools)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI. '
            'Пишешь обзоры инструментов: кратко, полезно, с примерами.'
        )
        user_prompt = (
            f'Напиши пост-обзор AI-инструмента: {tool["name"]}.\n'
            f'Что делает: {tool["desc"]}.\n\n'
            f'Формат: эмодзи + название, 2-3 предложения возможностей, '
            f'совет по применению, хештеги #AI #инструменты'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'🛠 {tool["name"]}\n\n'
                f'{tool["desc"]}. Отличный вариант для начала.\n\n'
                f'💡 Попробуйте бесплатный тариф.\n\n'
                f'#AI #инструменты'
            )

        used.append(tool['name'])
        self._save_json(self.tools_file, used)

        return post + f'\n\n🔗 {tool["url"]}'

    def generate_engagement_post(self):
        used = self._load_json(self.engagement_file)
        topics = [t for t in self._get_engagement_topics() if t not in used]

        if not topics:
            used.clear()
            topics = self._get_engagement_topics()

        topic = random.choice(topics)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI. '
            'Пишешь вовлекающие посты для обсуждения.'
        )
        user_prompt = (
            f'Напиши пост для Telegram на тему: "{topic}"\n\n'
            f'Формат: эмодзи 🔥, интрига, 1-2 предложения, '
            f'призыв написать мнение, хештеги #AI #обсуждение'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'💬 {topic}\n\n'
                f'Делитесь мнением в комментариях! 👇\n\n'
                f'#AI #обсуждение'
            )

        used.append(topic)
        self._save_json(self.engagement_file, used)

        return post

    def generate_fallback_post(self, post_type):
        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI. '
            'Стиль: коротко, полезно, с эмодзи.'
        )

        prompts = {
            'morning': 'Напиши интересный факт о нейросетях. Одно предложение — факт, одно — почему это круто.',
            'afternoon': 'Напиши короткий пост о том, как AI меняет повседневную жизнь. 3 примера.',
            'evening': 'Напиши вдохновляющий пост о будущем технологий. 2-3 предложения.',
        }

        user_prompt = prompts.get(post_type, prompts['morning'])
        post = self._call_groq(system_prompt, user_prompt)
        if post:
            return post + '\n\n#AI'

        fallbacks = {
            'morning': (
                '🤖 Знаете ли вы?\n\n'
                'Первый нейрокомпьютер — перцептрон — создан в 1958 году. '
                'Современные модели в миллиарды раз сложнее.\n\n'
                '#AI #факт'
            ),
            'afternoon': (
                '🛠 3 задачи, которые AI уже решает лучше человека:\n\n'
                '1️⃣ Анализ медицинских снимков\n'
                '2️⃣ Перевод текста\n'
                '3️⃣ Поиск аномалий в данных\n\n'
                '#AI #факт'
            ),
            'evening': (
                '🔥 Будущее уже здесь.\n\n'
                'Главный навык ближайших лет — работа с AI. '
                'Не бойтесь технологий, учитесь их использовать.\n\n'
                '#AI #мысли'
            ),
        }
        return fallbacks.get(post_type, fallbacks['morning'])
