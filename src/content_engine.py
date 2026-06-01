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
            'max_tokens': 800,
            'temperature': 0.9,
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

    def _source_name(self, url):
        if 'habr.com' in url:
            return '«Хабр»'
        if 'vc.ru' in url:
            return '«VC.ru»'
        if 'reddit.com' in url:
            return '«Reddit»'
        return 'иностранное издание'

    def generate_news_post(self, news_item):
        source = self._source_name(news_item['link'])
        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Твой стиль: дружелюбный эксперт, который объясняет сложное простыми словами.\n'
            f'Правила:\n'
            f'- Начинай пост с фразы вроде «Как пишет {source}» или «По информации {source}»\n'
            '- Рассказывай через примеры из жизни, а не сухие факты\n'
            '- Показывай, почему это важно лично для читателя\n'
            '- Короткие абзацы (1-3 предложения), энергично\n'
            '- Эмодзи — обязательно, но к месту\n'
            '- Тон: «Вау, это реально круто!» а не «ну, есть такая технология»\n'
            '- Закончи выводом или вопросом, чтобы захотелось обсудить\n'
            '- Не добавляй ссылку в конце — источник уже указан в начале'
        )
        user_prompt = (
            f'Напиши вирусный Telegram-пост на основе этой новости:\n'
            f'Источник: {source}\n'
            f'Заголовок: {news_item["title"]}\n'
            f'Детали: {news_item["summary"]}\n\n'
            f'Обязательно начни с фразы: «Как пишет {source}»\n\n'
            f'Структура:\n'
            f'1. Первая фраза — ссылка на источник\n'
            f'2. Суть — объяснение простыми словами (2-3 предложения)\n'
            f'3. Для чего это мне — практическая польза\n'
            f'4. Эмодзи в начале строк\n'
            f'Без ссылок в конце. Хештеги: #AI #новости'
        )
        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = self._fallback_news_post(news_item)
        return f'{post}', 'artificial intelligence technology'

    def _fallback_news_post(self, news_item):
        source = self._source_name(news_item['link'])
        return (
            f'Как пишет {source}…\n\n'
            f'{news_item["title"]}\n\n'
            f'{news_item["summary"][:250]}\n\n'
            f'Это меняет правила игры 🔥\n\n'
            f'#AI #новости'
        )

    def _get_ai_tools(self):
        return [
            {'name': 'Otter.ai', 'desc': 'расшифровывает встречи и лекции в реальном времени, сам ставит теги', 'url': 'https://otter.ai'},
            {'name': 'Mem', 'desc': 'умные заметки, которые сами связываются друг с другом и находят связи', 'url': 'https://mem.ai'},
            {'name': 'Tome', 'desc': 'создаёт сторителлинг-презентации и сайты из одной фразы', 'url': 'https://tome.app'},
            {'name': 'PhotoRoom', 'desc': 'убирает фон с фото за секунду, делает товарные карточки', 'url': 'https://photoroom.com'},
            {'name': 'Replicate', 'desc': 'запускает любые open-source нейросети в браузере', 'url': 'https://replicate.com'},
            {'name': 'Podcastle', 'desc': 'записывает и монтирует подкасты, убирает шумы, чистит голос', 'url': 'https://podcastle.ai'},
            {'name': 'Blackbox AI', 'desc': 'пишет код по описанию, работает поверх любой IDE', 'url': 'https://blackbox.ai'},
            {'name': 'Lexica', 'desc': 'поиск картинок от Stable Diffusion с возможностью переделать любую', 'url': 'https://lexica.art'},
            {'name': 'Runway ML', 'desc': 'редактирует видео текстом — убери объект, замени фон, замедли', 'url': 'https://runwayml.com'},
            {'name': 'Beautiful AI', 'desc': 'сам верстает красивые презентации, просто накидай текст', 'url': 'https://beautiful.ai'},
            {'name': 'Speechify', 'desc': 'озвучивает любые тексты голосами знаменитостей', 'url': 'https://speechify.com'},
            {'name': 'Copy.ai', 'desc': 'пишет письма, посты и рекламу за секунды', 'url': 'https://copy.ai'},
            {'name': 'Writesonic', 'desc': 'генератор контента для соцсетей — посты, сценарии, описания', 'url': 'https://writesonic.com'},
            {'name': 'Hugging Face', 'desc': 'тысячи бесплатных нейросетей с открытым кодом, можно тестить онлайн', 'url': 'https://huggingface.co'},
            {'name': 'Remove.bg', 'desc': 'убирает фон с фото за 5 секунд, лучше PhotoRoom в сложных кадрах', 'url': 'https://www.remove.bg'},
            {'name': 'Civitai', 'desc': 'сообщество, где выкладывают тысячи обученных моделей для генерации', 'url': 'https://civitai.com'},
            {'name': 'Lalal.ai', 'desc': 'разделяет песню на голос и инструменты, убирает вокал', 'url': 'https://www.lalal.ai'},
            {'name': 'Soundraw', 'desc': 'создаёт музыку под настроение, можно править каждый такт', 'url': 'https://soundraw.io'},
            {'name': 'Perchance', 'desc': 'генератор идей, персонажей и сюжетов для творчества', 'url': 'https://perchance.org'},
            {'name': 'DreamFusion', 'desc': 'создаёт 3D-модели из текста, без навыков моделирования', 'url': 'https://dreamfusion3d.github.io'},
            {'name': 'Namelix', 'desc': 'генерирует названия для брендов и стартапов', 'url': 'https://namelix.com'},
            {'name': 'Roam Research', 'desc': 'заметки с AI-связями, сам находит пересечения между идеями', 'url': 'https://roamresearch.com'},
            {'name': 'CrushOn AI', 'desc': 'нейросеть для общения с уникальными персонажами', 'url': 'https://crushon.ai'},
            {'name': 'Kolors', 'desc': 'бесплатный генератор изображений от Курумо, качество как Midjourney', 'url': 'https://kolors.com'},
            {'name': 'Synthesia', 'desc': 'создаёт видео с AI-аватаром — напиши текст, и он говорит', 'url': 'https://synthesia.io'},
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
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Твоя фишка: находишь малоизвестные, но реально полезные AI-инструменты '
            'и открываешь их аудитории.\n'
            'Никакого ChatGPT — только то, о чём мало кто знает.\n'
            f'Правила:\n'
            f"- Начинай пост ровно с фразы: «У нас сегодня необычная нейросеть: {tool['name']}»\n"
            '- Объясни, почему это скрытый гем, а не очередной GPT-клон\n'
            '- Покажи нестандартный сценарий использования\n'
            '- Коротко, энергично, без воды\n'
            '- В конце — призыв попробовать\n'
            '- Тон: друг поделился секретной находкой'
        )
        user_prompt = (
            f'Напиши пост про малоизвестный инструмент: {tool["name"]}\n'
            f'Что делает: {tool["desc"]}\n\n'
            f"Обязательно начни с фразы: «У нас сегодня необычная нейросеть: {tool['name']}»\n\n"
            f'Структура:\n'
            f'1. Интрига — почему про это мало кто знает\n'
            f'2. Что делает и кому реально пригодится (2-3 предложения)\n'
            f'3. Почему это лучше раскрученных аналогов\n'
            f'Хештеги: #AI #инструменты #редкость'
        )
        user_prompt = (
            f'Напиши пост про малоизвестный инструмент: {tool["name"]}\n'
            f'Что делает: {tool["desc"]}\n\n'
            f'Начни с фразы: «У нас сегодня необычная нейросеть: {tool["name"]}»\n\n'
            f'Структура:\n'
            f'1. Интрига — почему про это мало кто знает\n'
            f'2. Что делает и кому реально пригодится (2-3 предложения)\n'
            f'3. Почему это лучше раскрученных аналогов\n'
            f'Хештеги: #AI #инструменты #редкость'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'«У нас сегодня необычная нейросеть: {tool["name"]}»\n\n'
                f'{tool["desc"]}.\n\n'
                f'💡 Попробуй, это бесплатно!\n\n'
                f'#AI #инструменты #редкость'
            )

        used.append(tool['name'])
        self._save_json(self.tools_file, used)

        return f'{post}\n\n🔗 {tool["url"]}', 'technology tools workspace'

    def generate_engagement_post(self):
        used = self._load_json(self.engagement_file)
        topics = [t for t in self._get_engagement_topics() if t not in used]

        if not topics:
            used.clear()
            topics = self._get_engagement_topics()

        topic = random.choice(topics)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector». Твои посты — это повод для разговора.\n'
            'Правила:\n'
            '- Зацепи первой фразой: личный опыт, неожиданный факт, провокация\n'
            '- Вызови эмоцию — удивление, интерес, желание ответить\n'
            '- Закончи открытым вопросом, на который хочется ответить\n'
            '- Не будь скучным — это не учебник, а живой разговор\n'
            '- Эмодзи обязательно'
        )
        user_prompt = (
            f'Тема: {topic}\n\n'
            f'Напиши пост для обсуждения:\n'
            f'- Первая фраза — цепляет\n'
            f'- 2-3 предложения, которые подводят к вопросу\n'
            f'- Вопрос в конце (жирным)\n'
            f'- Хештеги: #AI #обсуждение'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'Давай честно: {topic.lower()} 🤔\n\n'
                f'У каждого свой опыт, и мне правда интересно узнать твоё мнение. '
                f'Напиши в комментариях — обсудим! 👇\n\n'
                f'#AI #обсуждение'
            )

        used.append(topic)
        self._save_json(self.engagement_file, used)

        return f'💬 Давай обсудим\n\n{post}', 'discussion communication'

    def generate_fallback_post(self, post_type):
        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Пиши так, чтобы читатель влюбился в тему с первого абзаца.\n'
            'Энергично, понятно, с примерами. Будто рассказываешь другу за кофе.\n'
            'Без занудства, без терминов, без воды.'
        )

        prompts = {
            'morning': (
                'Напиши утренний пост-настроение про нейросети. '
                'Вдохновляющий, лёгкий, с фактом, который удивит. '
                'Чтобы с утра захотелось узнать больше.'
            ),
            'afternoon': (
                'Напиши пост про то, как нейросети уже меняют жизнь обычных людей. '
                '3 конкретных примера, которые доказывают: будущее уже наступило. '
                'Энергично, с эмодзи.'
            ),
            'evening': (
                'Напиши вечерний пост-размышление: почему сейчас лучшее время, '
                'чтобы начать разбираться в AI. Без страха, без сложностей. '
                'С надеждой и интересом.'
            ),
        }

        user_prompt = prompts.get(post_type, prompts['morning'])
        post = self._call_groq(system_prompt, user_prompt)
        if post:
            return post + '\n\n#AI', 'artificial intelligence future'

        fallbacks = {
            'morning': (
                '☀️ Доброе утро с Vector!\n\n'
                'Знаешь, что самое крутое в нейросетях? '
                'Они не спят, не устают и учатся каждый день быстрее любого человека. '
                'Пока ты пил кофе — AI обработал миллион запросов.\n\n'
                'Каким будет твой первый вопрос нейросети сегодня? 🚀\n\n'
                '#AI #утро'
            ),
            'afternoon': (
                '🤖 AI уже в деле — 3 примера из жизни\n\n'
                '1️⃣ Перевод — ты даже не замечаешь, но браузер переводит страницы за секунду\n'
                '2️⃣ Фото — нейросеть на телефоне убирает шумы и делает кадры крутыми\n'
                '3️⃣ Поиск — Google, Яндекс, Perplexity выдают ответ раньше, чем ты допечатал\n\n'
                'AI уже рядом. Осталось научиться им пользоваться по-настоящему 💪\n\n'
                '#AI #факт'
            ),
            'evening': (
                '🌙 Мысль на ночь\n\n'
                'Нейросети не заменят человека. Их используют люди — '
                'а значит, тот, кто разбирается в AI, будет на шаг впереди.\n\n'
                'Не бойся нового. Лучше будь среди тех, кто понял это первым.\n\n'
                'Спокойной ночи и до завтра! 🤖\n\n'
                '#AI #мысли'
            ),
        }
        return fallbacks.get(post_type, fallbacks['morning']), 'artificial intelligence future'
