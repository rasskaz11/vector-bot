import requests
import json
import os
import random

NEWS_HOOKS = [
    'Ты только представь!',
    'Пока ты пил кофе, в мире AI случилось вот что',
    'Утро начинается с сюрпризов',
    'Держись за стул — сейчас будет интересно',
    'Новости, от которых просыпаешься даже без кофе',
    'Если думал, что видел всё — вот ещё повод удивиться',
    'Мир нейросетей не стоит на месте. Свежая новость',
    'Сегодняшний повод удивиться',
    'А вот и первая ласточка из мира AI',
    'Пока ты был занят, нейросети снова удивили',
]

IMAGE_QUERIES = [
    'artificial intelligence future',
    'technology abstract',
    'neural network digital art',
    'futuristic technology',
    'AI robot digital',
    'cyberpunk technology',
    'digital brain technology',
    'innovation technology',
    'machine learning abstract',
    'tech innovation digital',
]


class ContentEngine:
    def __init__(self, config):
        self.config = config
        self.tools_file = os.path.join(config.data_dir, 'used_tools.json')
        self.engagement_file = os.path.join(config.data_dir, 'used_engagement.json')
        self.facts_file = os.path.join(config.data_dir, 'used_facts.json')
        self.stories_file = os.path.join(config.data_dir, 'used_stories.json')
        self.myths_file = os.path.join(config.data_dir, 'used_myths.json')
        self._ensure_files()

    def _ensure_files(self):
        for fp in [self.tools_file, self.engagement_file, self.facts_file, self.stories_file, self.myths_file]:
            if not os.path.exists(fp):
                with open(fp, 'w', encoding='utf-8') as f:
                    json.dump([], f)

    def _load_json(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_json(self, path, data):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _img(self):
        return random.choice(IMAGE_QUERIES)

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
            return '\u00ab\u0425\u0430\u0431\u0440\u00bb'
        if 'vc.ru' in url:
            return '\u00abVC.ru\u00bb'
        if 'reddit.com' in url:
            return '\u00abReddit\u00bb'
        return '\u0438\u043d\u043e\u0441\u0442\u0440\u0430\u043d\u043d\u043e\u0435 \u0438\u0437\u0434\u0430\u043d\u0438\u0435'

    def generate_news_post(self, news_item):
        source = self._source_name(news_item['link'])
        hook = random.choice(NEWS_HOOKS)
        system_prompt = (
            'Ты \u2014 автор Telegram-канала \u00abVector\u00bb про нейросети и AI.\n'
            'Пиши ярко, энергично, будто рассказываешь другу за кофе.\n'
            f'Структура поста:\n'
            f'1. Интрига (2-3 предложения, которые подводят к новости)\n'
            f'2. Фраза \u00abКак пишет {source}\u00bb + суть новости простыми словами\n'
            f'3. Вывод: чем это полезно обычному человеку\n\n'
            f'Правила:\n'
            '- Каждый смысловой блок отделён пустой строкой\n'
            '- Эмодзи в начале каждого блока\n'
            '- Жирный шрифт для ключевых фраз через **текст**\n'
            '- Без ссылок. Без канцелярита'
        )
        user_prompt = (
            f'Напиши пост на основе этой новости. Заголовок: {news_item["title"]}\n'
            f'Детали: {news_item["summary"]}\n\n'
            f'Начни с этого: \u00ab{hook}\u00bb\n\n'
            f'Потом плавно подведи к источнику: \u00abКак пишет {source}\u00bb\n\n'
            f'Закончи практическим выводом. Хештеги: #AI #новости'
        )
        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = self._fallback_news_post(news_item)
        return post, self._img()

    def _fallback_news_post(self, news_item):
        source = self._source_name(news_item['link'])
        hook = random.choice(NEWS_HOOKS)
        return (
            f'{hook}\n\n'
            f'{news_item["title"]}\n\n'
            f'Как пишет {source}, {news_item["summary"][:250]}\n\n'
            f'Вывод: стоит следить за этой темой, это меняет правила игры\n\n'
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
            {'name': 'Runway ML', 'desc': 'редактирует видео текстом \u2014 убери объект, замени фон, замедли', 'url': 'https://runwayml.com'},
            {'name': 'Beautiful AI', 'desc': 'сам верстает красивые презентации, просто накидай текст', 'url': 'https://beautiful.ai'},
            {'name': 'Speechify', 'desc': 'озвучивает любые тексты голосами знаменитостей', 'url': 'https://speechify.com'},
            {'name': 'Copy.ai', 'desc': 'пишет письма, посты и рекламу за секунды', 'url': 'https://copy.ai'},
            {'name': 'Writesonic', 'desc': 'генератор контента для соцсетей \u2014 посты, сценарии, описания', 'url': 'https://writesonic.com'},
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
            {'name': 'Synthesia', 'desc': 'создаёт видео с AI-аватаром \u2014 напиши текст, и он говорит', 'url': 'https://synthesia.io'},
        ]

    def generate_tool_review(self):
        used = self._load_json(self.tools_file)
        tools = [t for t in self._get_ai_tools() if t['name'] not in used]

        if not tools:
            used.clear()
            tools = self._get_ai_tools()

        tool = random.choice(tools)

        system_prompt = (
            'Ты \u2014 автор Telegram-канала \u00abVector\u00bb про нейросети и AI.\n'
            'Находишь редкие AI-инструменты и рассказываешь о них.\n'
            'Стиль: друг, который нашёл скрытый гем и хочет поделиться.\n\n'
            f'Структура:\n'
            f"1. Начни с фразы: \u00abУ нас сегодня необычная нейросеть: {tool['name']}\u00bb\n"
            f'2. Один абзац \u2014 что делает (простыми словами)\n'
            f'3. Один абзац \u2014 кому и когда пригодится\n'
            f'4. Один абзац \u2014 почему это круто и чем лучше аналогов\n\n'
            'Правила:\n'
            '- Каждый абзац отделён пустой строкой\n'
            '- Эмодзи в начале каждого абзаца\n'
            '- **жирный** для названия и ключевых фраз\n'
            '- Не добавляй ссылку в конце'
        )
        user_prompt = (
            f'Инструмент: {tool["name"]}\n'
            f'Описание: {tool["desc"]}\n\n'
            f"Начни с: \u00abУ нас сегодня необычная нейросеть: {tool['name']}\u00bb\n"
            f'Расскажи, чем этот инструмент полезен. Хештеги: #AI #инструменты #редкость'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'\u00abУ нас сегодня необычная нейросеть: {tool["name"]}\u00bb\n\n'
                f'**Что это:** {tool["desc"]}.\n\n'
                f'**Кому пригодится:** всем, кто хочет упростить рутину и '
                f'попробовать что-то новое.\n\n'
                f'**Почему это круто:** мало кто знает про эту штуку, '
                f'а она реально облегчает жизнь.\n\n'
                f'Попробуй, это бесплатно!\n\n'
                f'#AI #инструменты #редкость'
            )

        used.append(tool['name'])
        self._save_json(self.tools_file, used)

        return post, self._img()

    def _get_engagement_topics(self):
        return [
            'Какую нейросеть ты пробовал впервые?',
            'Боишься ли ты, что AI заберёт твою работу?',
            'Сколько ты готов платить за полезную нейросеть?',
            'Какой AI-инструмент тебе реально помог?',
            'Что бы ты хотел сделать с помощью нейросети?',
            'Стоит ли учиться работать с AI прямо сейчас?',
        ]

    def generate_engagement_post(self):
        used = self._load_json(self.engagement_file)
        topics = [t for t in self._get_engagement_topics() if t not in used]

        if not topics:
            used.clear()
            topics = self._get_engagement_topics()

        topic = random.choice(topics)

        system_prompt = (
            'Ты \u2014 автор Telegram-канала \u00abVector\u00bb. Твои посты \u2014 повод для разговора.\n'
            'Структура:\n'
            '- Первый абзац: личная история или неожиданный факт (цепляет)\n'
            '- Второй абзац: раскрытие темы (2 предложения)\n'
            '- Третий: открытый вопрос в **жирном** шрифте\n\n'
            'Правила:\n'
            '- Абзацы разделены пустыми строками\n'
            '- Эмодзи в каждом абзаце\n'
            '- Вопрос жирным в конце'
        )
        user_prompt = (
            f'Тема: {topic}\n\n'
            f'Напиши пост для обсуждения по структуре выше. '
            f'Хештеги: #AI #обсуждение'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'Давай честно: {topic.lower()}\n\n'
                f'У каждого из нас свой опыт. Кто-то уже вовсю пользуется нейросетями, '
                f'кто-то только присматривается.\n\n'
                f'**А что думаешь ты?**\n\n'
                f'#AI #обсуждение'
            )

        used.append(topic)
        self._save_json(self.engagement_file, used)

        return post, self._img()

    def _get_facts(self):
        return [
            'Первая нейросеть была создана в 1958 году. Она называлась \u00abПерцептрон\u00bb и умела отличать квадраты от треугольников.',
            'ChatGPT набирал 1 миллион пользователей за 5 дней. Netflix понадобилось 3,5 года.',
            'Нейросети уже пишут музыку, которую люди не могут отличить от написанной композиторами.',
            'Современный AI потребляет меньше энергии на одну операцию, чем мозг человека на одно действие.',
            'Midjourney \u2014 нейросеть, которая рисует \u2014 обучалась на 5 миллиардах изображений.',
            'Каждую минуту нейросети обрабатывают больше данных, чем все человечество 100 лет назад.',
            'Искусственный интеллект уже диагностирует рак точнее, чем врачи-онкологи.',
            'Нейросеть DeepMind научилась играть в игры, не зная правил \u2014 просто методом проб и ошибок.',
        ]

    def generate_fact_post(self):
        used = self._load_json(self.facts_file)
        items = [f for f in self._get_facts() if f not in used]

        if not items:
            used.clear()
            items = self._get_facts()

        fact = random.choice(items)

        system_prompt = (
            'Ты \u2014 автор Telegram-канала \u00abVector\u00bb про нейросети и AI.\n'
            'Твоя задача: взять сухой факт и сделать из него увлекательный мини-пост.\n'
            'Структура:\n'
            '- Первый абзац: интрига, которая подводит к факту\n'
            '- Второй абзац: сам факт (жирным шрифтом)\n'
            '- Третий абзац: почему это удивительно + эмодзи\n\n'
            'Правила: абзацы через пустую строку, эмодзи, **жирный**, без ссылок'
        )
        user_prompt = (
            f'Факт: {fact}\n\n'
            f'Сделай из него пост по структуре выше. '
            f'Хештеги: #AI #факт'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'А ты знал, что\u2026\n\n'
                f'**{fact}**\n\n'
                f'Вот такие дела. Мир нейросетей удивляет каждый день!\n\n'
                f'#AI #факт'
            )

        used.append(fact)
        self._save_json(self.facts_file, used)

        return post, self._img()

    def _get_stories(self):
        return [
            'Художник использовал Midjourney, чтобы создать комикс за 3 дня вместо 3 месяцев.',
            'Студент с помощью ChatGPT написал диплом за неделю и защитил его на отлично.',
            'Врачи используют AI для анализа снимков МРТ \u2014 нейросеть находит опухоли быстрее человека.',
            'Фермеры в Японии используют AI для сортировки огурцов \u2014 нейросеть отбирает идеальные.',
            'Музыкант создал альбом с помощью Suno и подписал контракт с лейблом.',
            'Переводчик с опытом 10 лет начал использовать DeepL и теперь делает работу за 2 часа вместо 8.',
            'Дизайнер сэкономил 40 часов на верстке, используя AI-инструменты для генерации макетов.',
            'Стартап из 2 человек с помощью AI создал приложение, которое скачали 100 000 раз.',
        ]

    def generate_story_post(self):
        used = self._load_json(self.stories_file)
        items = [s for s in self._get_stories() if s not in used]

        if not items:
            used.clear()
            items = self._get_stories()

        story = random.choice(items)

        system_prompt = (
            'Ты \u2014 автор Telegram-канала \u00abVector\u00bb про нейросети и AI.\n'
            'Ты рассказываешь реальные истории людей, которым AI изменил жизнь.\n'
            'Структура:\n'
            '- Первый абзац: завязка (кто, где, какая проблема)\n'
            '- Второй абзац: как AI решил проблему\n'
            '- Третий абзац: результат и вывод\n\n'
            'Правила: абзацы через пустую строку, эмодзи, **жирный**, без ссылок'
        )
        user_prompt = (
            f'История: {story}\n\n'
            f'Сделай из неё пост по структуре выше. '
            f'Хештеги: #AI #история'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'Реальная история \u2014 как AI меняет жизнь обычных людей\n\n'
                f'{story}\n\n'
                f'Вот так нейросети уже сегодня делают жизнь проще. '
                f'А что мешает тебе попробовать?\n\n'
                f'#AI #история'
            )

        used.append(story)
        self._save_json(self.stories_file, used)

        return post, self._img()

    def _get_myths(self):
        return [
            'AI заменит всех людей. \u2014 На самом деле AI создаёт новые профессии и освобождает от рутины.',
            'Нейросетям можно доверять на 100%. \u2014 AI может ошибаться и выдумывать факты (это называется галлюцинации).',
            'AI \u2014 это сознание. \u2014 Нейросети не думают, они просто подбирают правильные слова на основе статистики.',
            'Чтобы пользоваться AI, нужно уметь программировать. \u2014 Большинство нейросетей работают через чат или кнопки.',
            'AI украдёт твои данные. \u2014 Данные уходят только если ты сам их загрузишь, нейросеть не лезет в твой телефон.',
            'Нейросети дорогие. \u2014 Есть десятки мощных бесплатных нейросетей: DeepSeek, Leonardo, Suno, Stable Diffusion.',
        ]

    def generate_myth_post(self):
        used = self._load_json(self.myths_file)
        items = [m for m in self._get_myths() if m not in used]

        if not items:
            used.clear()
            items = self._get_myths()

        myth = random.choice(items)

        system_prompt = (
            'Ты \u2014 автор Telegram-канала \u00abVector\u00bb про нейросети и AI.\n'
            'Ты развенчиваешь мифы об AI простым языком.\n'
            'Структура:\n'
            '- Первый абзац: популярный миф (жирным)\n'
            '- Второй абзац: почему люди так думают\n'
            '- Третий абзац: правда (с эмодзи)\n\n'
            'Правила: абзацы через пустую строку, эмодзи, **жирный**, без ссылок'
        )
        user_prompt = (
            f'Миф: {myth}\n\n'
            f'Сделай пост по структуре выше, развей этот миф. '
            f'Хештеги: #AI #мифы'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            parts = myth.split(' \u2014 ')
            myth_part = parts[0] if len(parts) > 1 else myth
            truth_part = parts[1] if len(parts) > 1 else myth
            post = (
                f'**{myth_part}**\n\n'
                f'Многие так думают, и это неудивительно \u2014 '
                f'про нейросети ходит много страшилок.\n\n'
                f'На самом деле: {truth_part}\n\n'
                f'#AI #мифы'
            )

        used.append(myth)
        self._save_json(self.myths_file, used)

        return post, self._img()

    def generate_fallback_post(self, post_type):
        system_prompt = (
            'Ты \u2014 автор Telegram-канала \u00abVector\u00bb про нейросети и AI.\n'
            'Пиши ярко, с эмодзи, абзацы через пустую строку. '
            'Для важных фраз используй **жирный** шрифт.'
        )

        prompts = {
            'morning': (
                'Напиши утренний пост-настроение про нейросети. '
                'Вдохновляющий, лёгкий, с фактом, который удивит. '
                'Чтобы с утра захотелось узнать больше.'
            ),
            'afternoon': (
                'Напиши пост про то, как нейросети уже меняют жизнь обычных людей. '
                '3 конкретных примера через точку. Каждый пример с эмодзи.'
            ),
            'evening': (
                'Напиши вечерний пост-размышление: почему сейчас лучшее время, '
                'чтобы начать разбираться в AI. Без страха, с интересом.'
            ),
        }

        user_prompt = prompts.get(post_type, prompts['morning'])
        post = self._call_groq(system_prompt, user_prompt)
        if post:
            return post + '\n\n#AI', self._img()

        fallbacks = {
            'morning': (
                'Доброе утро!\n\n'
                'Знаешь, что самое крутое в нейросетях? '
                'Они не спят, не устают и учатся каждый день быстрее любого человека. '
                'Пока ты пил кофе \u2014 AI обработал миллион запросов.\n\n'
                '**Каким будет твой первый вопрос нейросети сегодня?**\n\n'
                '#AI #утро'
            ),
            'afternoon': (
                'AI уже в деле \u2014 3 примера из жизни\n\n'
                'Перевод \u2014 браузер переводит страницы за секунду\n'
                'Фото \u2014 нейросеть на телефоне убирает шумы\n'
                'Поиск \u2014 Google выдаёт ответ раньше, чем ты допечатал\n\n'
                '**AI уже рядом. Осталось научиться им пользоваться**\n\n'
                '#AI #факт'
            ),
            'evening': (
                'Мысль на ночь\n\n'
                'Нейросети не заменят человека. Их используют люди \u2014 '
                'а значит, тот, кто разбирается в AI, будет на шаг впереди.\n\n'
                '**Не бойся нового. Будь среди тех, кто понял это первым.**\n\n'
                '#AI #мысли'
            ),
        }
        return fallbacks.get(post_type, fallbacks['morning']), self._img()
