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
            'Аудитория — новички, которые ничего не понимают в AI. '
            'Пиши простым языком, без сложных терминов. '
            'Коротко, понятно, с примерами из жизни. Используй эмодзи.'
        )
        user_prompt = (
            f'Объясни эту новость простыми словами:\n'
            f'"{news_item["title"]}"\n\n'
            f'{news_item["summary"]}\n\n'
            f'Напиши пост для Telegram:\n'
            f'- Короткий заголовок (до 40 символов) с эмодзи\n'
            f'- 3-4 предложения простым языком\n'
            f'- Напиши, чем это полезно обычному человеку\n'
            f'- Хештеги: #AI #новости'
        )
        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = self._fallback_news_post(news_item)
        return post + f'\n\n🔗 {news_item["link"]}', 'artificial intelligence technology'

    def _fallback_news_post(self, news_item):
        return (
            f'🤖 {news_item["title"][:50]}\n\n'
            f'{news_item["summary"][:200]}\n\n'
            f'#AI #новости\n\n'
            f'🔗 {news_item["link"]}'
        )

    def _get_ai_tools(self):
        return [
            {'name': 'ChatGPT', 'desc': 'помогает писать тексты, код, отвечать на вопросы', 'url': 'https://chatgpt.com'},
            {'name': 'Claude', 'desc': 'анализирует документы, работает с длинными текстами', 'url': 'https://claude.ai'},
            {'name': 'Perplexity', 'desc': 'умный поисковик — сам находит ответы в интернете', 'url': 'https://perplexity.ai'},
            {'name': 'YandexGPT', 'desc': 'российская нейросеть от Яндекса, понимает русский', 'url': 'https://yandex.cloud'},
            {'name': 'GigaChat', 'desc': 'нейросеть от Сбера, бесплатно', 'url': 'https://gigachat.ai'},
            {'name': 'Leonardo AI', 'desc': 'рисует картинки по описанию, есть бесплатные токены', 'url': 'https://leonardo.ai'},
            {'name': 'Suno', 'desc': 'создаёт музыку из текста', 'url': 'https://suno.com'},
            {'name': 'DeepSeek', 'desc': 'бесплатная нейросеть, как GPT, только даром', 'url': 'https://chat.deepseek.com'},
            {'name': 'Stable Diffusion', 'desc': 'рисует картинки, бесплатно и с открытым кодом', 'url': 'https://stability.ai'},
            {'name': 'Gamma', 'desc': 'делает презентации за минуту', 'url': 'https://gamma.app'},
            {'name': 'ElevenLabs', 'desc': 'озвучивает текст голосом, звучит как живой человек', 'url': 'https://elevenlabs.io'},
            {'name': 'Notion AI', 'desc': 'умные заметки, которые сами пишут тексты', 'url': 'https://notion.so'},
        ]

    def _get_engagement_topics(self):
        return [
            'Какую нейросеть ты пробовал впервые?',
            'Боишься ли ты, что AI заберёт твою работу?',
            'Сколько ты готов платить за полезную нейросеть?',
            'Какой AI-инструмент тебе реально помог?',
            'Что бы ты хотел сделать с помощью нейросети?',
            'Стоит ли учиться работать с AI прямо сейчас?',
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
            'Аудитория — новички. Объясняешь инструменты максимально просто. '
            'Коротко, по делу, без воды.'
        )
        user_prompt = (
            f'Напиши пост про AI-инструмент: {tool["name"]}.\n'
            f'Что делает: {tool["desc"]}.\n\n'
            f'Напиши для новичков:\n'
            f'- Эмодзи + название\n'
            f'- 2-3 предложения, что это и зачем нужно\n'
            f'- Совет: кому и когда пригодится\n'
            f'- Хештеги: #AI #инструменты'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'🛠 {tool["name"]}\n\n'
                f'{tool["desc"]}.\n\n'
                f'💡 Бесплатно, попробуй!\n\n'
                f'#AI #инструменты'
            )

        used.append(tool['name'])
        self._save_json(self.tools_file, used)

        return post + f'\n\n🔗 {tool["url"]}', 'technology tools workspace'

    def generate_engagement_post(self):
        used = self._load_json(self.engagement_file)
        topics = [t for t in self._get_engagement_topics() if t not in used]

        if not topics:
            used.clear()
            topics = self._get_engagement_topics()

        topic = random.choice(topics)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI. '
            'Пиши просто и дружелюбно. Задавай вопросы, вызывай обсуждение.'
        )
        user_prompt = (
            f'Напиши пост для обсуждения на тему: "{topic}"\n\n'
            f'Коротко, эмодзи 🔥, 1-2 предложения + вопрос в конце. '
            f'Хештеги: #AI #обсуждение'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'💬 {topic}\n\n'
                f'Пиши в комментариях! 👇\n\n'
                f'#AI #обсуждение'
            )

        used.append(topic)
        self._save_json(self.engagement_file, used)

        return post, 'discussion communication'

    def generate_fallback_post(self, post_type):
        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI. '
            'Пиши для новичков: просто, коротко, с эмодзи.'
        )

        prompts = {
            'morning': 'Напиши простой и интересный факт о нейросетях для новичка. Без сложных слов.',
            'afternoon': 'Напиши, как AI уже помогает людям в повседневной жизни. 3 простых примера.',
            'evening': 'Короткий пост о том, почему стоит начать изучать нейросети уже сегодня.',
        }

        user_prompt = prompts.get(post_type, prompts['morning'])
        post = self._call_groq(system_prompt, user_prompt)
        if post:
            return post + '\n\n#AI', 'artificial intelligence future'

        fallbacks = {
            'morning': (
                '🤖 Простой факт\n\n'
                'Нейросети — это программы, которые учатся на примерах. '
                'Как человек: показали 1000 кошек — узнаёт кошку. '
                'Только нейросеть учится в миллион раз быстрее.\n\n'
                '#AI #факт'
            ),
            'afternoon': (
                '🛠 AI уже помогает тебе каждый день:\n'
                '1️⃣ Перевод текста в браузере\n'
                '2️⃣ Умные рекомендации в YouTube\n'
                '3️⃣ Автоответы в почте\n\n'
                'И это только начало!\n\n'
                '#AI #факт'
            ),
            'evening': (
                '🔥 Не бойся нейросетей.\n\n'
                'AI — это не замена человеку, а инструмент. '
                'Как когда-то компьютер или интернет. '
                'Кто научится — тот будет в плюсе.\n\n'
                '#AI #мысли'
            ),
        }
        return fallbacks.get(post_type, fallbacks['morning']), 'artificial intelligence future'
