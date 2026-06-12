import requests
import json
import os
import random
from datetime import datetime, timedelta

from src.prompts_db import PROMPT_CATEGORIES, PROMPT_CATEGORY_NAMES

NEWS_HOOKS = [
    '\U0001f525 \u0422\u044b \u0442\u043e\u043b\u044c\u043a\u043e \u043f\u0440\u0435\u0434\u0441\u0442\u0430\u0432\u044c!',
    '\u2615 \u041f\u043e\u043a\u0430 \u0442\u044b \u043f\u0438\u043b \u043a\u043e\u0444\u0435, \u0432 \u043c\u0438\u0440\u0435 AI \u0441\u043b\u0443\u0447\u0438\u043b\u043e\u0441\u044c \u0432\u043e\u0442 \u0447\u0442\u043e',
    '\U0001f92f \u0423\u0442\u0440\u043e \u043d\u0430\u0447\u0438\u043d\u0430\u0435\u0442\u0441\u044f \u0441 \u0441\u044e\u0440\u043f\u0440\u0438\u0437\u043e\u0432',
    '\U0001f680 \u0414\u0435\u0440\u0436\u0438\u0441\u044c \u0437\u0430 \u0441\u0442\u0443\u043b \u2014 \u0441\u0435\u0439\u0447\u0430\u0441 \u0431\u0443\u0434\u0435\u0442 \u0438\u043d\u0442\u0435\u0440\u0435\u0441\u043d\u043e',
    '\U0001f4a5 \u041d\u043e\u0432\u043e\u0441\u0442\u0438, \u043e\u0442 \u043a\u043e\u0442\u043e\u0440\u044b\u0445 \u043f\u0440\u043e\u0441\u044b\u043f\u0430\u0435\u0448\u044c\u0441\u044f \u0434\u0430\u0436\u0435 \u0431\u0435\u0437 \u043a\u043e\u0444\u0435',
    '\U0001f60f \u0415\u0441\u043b\u0438 \u0434\u0443\u043c\u0430\u043b, \u0447\u0442\u043e \u0432\u0438\u0434\u0435\u043b \u0432\u0441\u0451 \u2014 \u0432\u043e\u0442 \u0435\u0449\u0451 \u043f\u043e\u0432\u043e\u0434 \u0443\u0434\u0438\u0432\u0438\u0442\u044c\u0441\u044f',
    '\U0001f916 \u041c\u0438\u0440 \u043d\u0435\u0439\u0440\u043e\u0441\u0435\u0442\u0435\u0439 \u043d\u0435 \u0441\u0442\u043e\u0438\u0442 \u043d\u0430 \u043c\u0435\u0441\u0442\u0435. \u0421\u0432\u0435\u0436\u0430\u044f \u043d\u043e\u0432\u043e\u0441\u0442\u044c',
    '\U0001f4a1 \u0421\u0435\u0433\u043e\u0434\u043d\u044f\u0448\u043d\u0438\u0439 \u043f\u043e\u0432\u043e\u0434 \u0443\u0434\u0438\u0432\u0438\u0442\u044c\u0441\u044f',
    '\U0001f426 \u0410 \u0432\u043e\u0442 \u0438 \u043f\u0435\u0440\u0432\u0430\u044f \u043b\u0430\u0441\u0442\u043e\u0447\u043a\u0430 \u0438\u0437 \u043c\u0438\u0440\u0430 AI',
    '\U0001f4a3 \u041f\u043e\u043a\u0430 \u0442\u044b \u0431\u044b\u043b \u0437\u0430\u043d\u044f\u0442, \u043d\u0435\u0439\u0440\u043e\u0441\u0435\u0442\u0438 \u0441\u043d\u043e\u0432\u0430 \u0443\u0434\u0438\u0432\u0438\u043b\u0438',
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
    'AI medicine healthcare',
    'AI education learning',
    'AI art creative technology',
    'AI music composition',
    'data center servers',
    'AI chip semiconductor',
    'virtual reality headset',
    'augmented reality glasses',
    'AI coding programming',
    'robot automation factory',
    'autonomous car driving',
    'AI space exploration',
    'quantum computing',
    'AI finance banking',
    'AI agriculture farming',
    'sustainable energy solar',
    'AI climate change',
    'deep learning visualization',
    'computer vision object detection',
    'natural language processing',
    'AI video generation',
    'AI voice assistant smart speaker',
    'AI gaming graphics',
    'startup office team',
    'AI ethics regulation',
    'AI security cybersecurity',
    'brain computer interface',
    'AI biotechnology dna',
    'neural network abstract art',
    'AI fashion design',
    '3D printing technology',
    'AI translation language',
    'drone delivery technology',
    'smart city future',
    'AI content creation',
    'AI business analytics',
    'cloud computing technology',
    'AI animation character',
    'blockchain AI convergence',
    'AI research laboratory',
    'human robot collaboration',
    'edge computing iot',
    'AI customer service chatbot',
]

STYLE_RULES = (
    'Стиль:\n'
    '- Каждый пост начинается с яркого эмодзи + интриги или мемной фразы\n'
    '- Эмодзи ОБЯЗАТЕЛЬНЫ: минимум 2-3 за пост, в начале абзацев для акцента\n'
    '- Короткие абзацы (1-3 предложения), разделены пустой строкой\n'
    '- Хештеги только в самом конце, через пустую строку от текста. Пример:\n'
    '  «...открытый вопрос читателю?\n\n'
    '  #AI #тема»\n'
    '- Без канцелярита и официоза — как будто рассказываешь другу за пивом\n'
    '- В конце поста обязательно открытый вопрос читателю, чтобы ему захотелось ответить\n'
    '- Конкретные цифры и факты вместо общих фраз\n'
    '- Сложные термины — через бытовые аналогии\n'
    '- Можно мемные выражения: «залипаешь», «ну ок», «сорян», «вау-эффект»\n'
    '- Без ссылок\n'
    '- Никаких звёздочек, маркдауна — только чистый текст\n'
)

FALLBACK_PROMPT_HOOKS = {
    'chatgpt_writing': 'Хочешь, чтобы твои финансы работали на тебя, '
        'а не ты на них? ChatGPT составит персональный финплан за 10 секунд.',
    'chatgpt_code': 'Устал топтаться на одном грейде? '
        'Этот промпт распишет тебе дорожную карту до Senior с конкретными шагами.',
    'midjourney': 'Отправлял резюме в 50 компаний и тишина? '
        'AI напишет сопроводительное, которое пройдёт любой скрининг.',
    'stable_diffusion': 'Хочешь привести тело в форму, но нет денег на тренера? '
        'ChatGPT составит программу тренировок под твои цели и инвентарь.',
    'chatgpt_business': 'Нет идей для стартапа? '
        'Этот промпт заставит AI придумать бизнес-модель с юнит-экономикой.',
    'perplexity': 'Нужно разобраться в сложной теме за вечер? '
        'Perplexity проведёт исследование уровня докторской диссертации.',
    'chatgpt_design': 'Мечтаешь перепланировать квартиру, но дизайнер дорого? '
        'ChatGPT придумает планировку, зонирование и цветовую схему.',
    'dalle': 'Тревога не даёт спать, а к психологу идти страшно? '
        'AI проведёт сессию КПТ-терапии прямо в чате.',
    'chatgpt_productivity': 'Постоянно прокрастинируешь и ничего не успеваешь? '
        'ChatGPT выстроит твою систему продуктивности как у Илона Маска.',
    'claude': 'Боишься переговоров и не знаешь, что сказать? '
        'Claude подготовит сценарий и научит отражать возражения.',
}

class ContentEngine:
    def __init__(self, config):
        self.config = config
        self.tools_file = os.path.join(config.data_dir, 'used_tools.json')
        self.engagement_file = os.path.join(config.data_dir, 'used_engagement.json')
        self.facts_file = os.path.join(config.data_dir, 'used_facts.json')
        self.stories_file = os.path.join(config.data_dir, 'used_stories.json')
        self.myths_file = os.path.join(config.data_dir, 'used_myths.json')
        self.prompts_file = os.path.join(config.data_dir, 'used_prompts.json')
        self.images_file = os.path.join(config.data_dir, 'used_images.json')
        self._ensure_files()

    def _ensure_files(self):
        for fp in [self.tools_file, self.engagement_file, self.facts_file, self.stories_file, self.myths_file, self.prompts_file, self.images_file]:
            if not os.path.exists(fp):
                with open(fp, 'w', encoding='utf-8') as f:
                    json.dump([], f)

    def _load_json(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_json(self, path, data):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _img(self, post_context=''):
        if post_context and self.config.groq_api_key:
            try:
                prompt = (
                    'Ты — помощник для подбора поисковых запросов к картинкам на Pexels.\n'
                    'Напиши ОДИН короткий запрос на английском (3-6 слов) для поиска '
                    'изображения, которое идеально подойдёт к этому посту.\n'
                    'Только запрос, без кавычек, точек и лишнего текста.'
                )
                query = self._call_groq(prompt, post_context, max_tokens=50, temperature=0.7)
                if query and len(query) < 100:
                    return query.strip()
            except Exception:
                pass

        used = self._load_json(self.images_file)
        available = [q for q in IMAGE_QUERIES if q not in used]
        if not available:
            used.clear()
            available = list(IMAGE_QUERIES)
        choice = random.choice(available)
        used.append(choice)
        self._save_json(self.images_file, used)
        return choice

    def _load_used(self, path):
        data = self._load_json(path)
        if not data:
            return []
        if isinstance(data[0], str):
            old = data
            data = [{'item': item, 'date': '2000-01-01'} for item in old]
            self._save_json(path, data)
        return data

    def _get_unused(self, all_items, used_data, key=None):
        used_items = {u['item'] for u in used_data}
        if key:
            return [i for i in all_items if key(i) not in used_items]
        return [i for i in all_items if i not in used_items]

    def _recycle_used(self, used_data, days=30):
        cutoff = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        return [u for u in used_data if u.get('date', '2000-01-01') >= cutoff]

    def _mark_used(self, path, item_key, used_data):
        used_data.append({'item': item_key, 'date': datetime.now().strftime('%Y-%m-%d')})
        self._save_json(path, used_data)

    def _call_groq(self, system_prompt, user_prompt, max_tokens=1500, temperature=1.0):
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
            'max_tokens': max_tokens,
            'temperature': temperature,
        }
        try:
            resp = requests.post(
                self.config.groq_api_url,
                headers=headers,
                json=payload,
                timeout=45,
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
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Пиши как другу: с юмором, без пафоса, но по делу.\n'
            'Твоя цель — чтобы читатель улыбнулся, удивился '
            'и сказал: «Ого, надо попробовать!»\n\n'
            'Формат:\n'
            '- Эмодзи + интрига или мемная фраза в первой строке\n'
            '- Суть новости простыми словами (что за технология, как работает, почему это круто)\n'
            '- Ссылка на источник по ходу дела\n'
            '- Вывод: чем это полезно обычному человеку\n'
            '- Открытый вопрос в конце\n\n'
            f'Источник: {source}\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'Напиши уникальный пост на основе этой новости. '
            f'Не повторяй формулировок из прошлых постов.\n'
            f'Заголовок: {news_item["title"]}\n'
            f'Детали: {news_item["summary"]}\n\n'
            f'Вот идея для начала (можешь использовать, а можешь придумать свою): «{hook}»\n\n'
            f'Упомяни источник — {source} — но не через шаблон "Как пишет", а органично.\n'
            f'Добавь аналогию или пример из жизни. '
            f'Придумай свежий угол подачи, не как в прошлый раз. '
            f'Закончи выводом и вопросом. '
            f'Хештеги: #AI #новости'
        )
        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = self._fallback_news_post(news_item)
        return post, self._img(post)

    def _fallback_news_post(self, news_item):
        source = self._source_name(news_item['link'])
        hook = random.choice(NEWS_HOOKS)
        return (
            f'{hook}\n\n'
            f'{news_item["title"]}\n\n'
            f'По информации {source}, '
            f'{news_item["summary"][:350]}\n\n'
            f'Короче: это не просто очередная новость, '
            f'а тренд, который уже меняет индустрию.\n\n'
            f'Как думаешь, это надолго или очередной хайп? 🤔\n\n'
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
            {'name': 'DeepSeek', 'desc': 'бесплатная AI-модель, которая считает лучше ChatGPT, открытый код', 'url': 'https://deepseek.com'},
            {'name': 'Perplexity', 'desc': 'AI-поисковик с ответами и ссылками на источники в реальном времени', 'url': 'https://perplexity.ai'},
            {'name': 'Claude', 'desc': 'AI-ассистент, который пишет длинные тексты лучше всех конкурентов', 'url': 'https://claude.ai'},
            {'name': 'Gamma', 'desc': 'создаёт презентации, документы и сайты из промпта за минуту', 'url': 'https://gamma.app'},
            {'name': 'ElevenLabs', 'desc': 'озвучивает текст любым голосом с эмоциями, можно клонировать голос', 'url': 'https://elevenlabs.io'},
            {'name': 'Suno', 'desc': 'создаёт полноценные песни с голосом из текста — любой жанр', 'url': 'https://suno.com'},
            {'name': 'Udio', 'desc': 'генератор музыки с качеством продакшна, конкурирует с Suno', 'url': 'https://udio.com'},
            {'name': 'Kandinsky', 'desc': 'бесплатный генератор картинок от Сбера, работает на русском', 'url': 'https://kandinsky.sber.ru'},
            {'name': 'YandexGPT', 'desc': 'российская AI-модель от Яндекса, встроена в Алису и браузер', 'url': 'https://yandex.cloud'},
            {'name': 'GigaChat', 'desc': 'нейросеть от Сбера, умеет рисовать и отвечать на русском', 'url': 'https://gigachat.ai'},
            {'name': 'Notion AI', 'desc': 'AI внутри Notion — пишет заметки, резюмирует, генерирует идеи', 'url': 'https://notion.so'},
            {'name': 'Canva AI', 'desc': 'дизайн-платформа с AI: генерация картинок, удаление фона, анимация', 'url': 'https://canva.com'},
            {'name': 'Adobe Firefly', 'desc': 'генеративная AI от Adobe для фотошопа — вставь объект, расширь фон', 'url': 'https://firefly.adobe.com'},
            {'name': 'Descript', 'desc': 'редактор видео и аудио текстом — удали слова, вставь фразу, убери шум', 'url': 'https://descript.com'},
            {'name': 'Julius AI', 'desc': 'анализирует данные в Excel и Google Sheets, строит графики по тексту', 'url': 'https://julius.ai'},
            {'name': 'Munch', 'desc': 'нарезает длинные видео на короткие клипы для Reels/TikTok с помощью AI', 'url': 'https://munch.ai'},
            {'name': 'Pictory', 'desc': 'создаёт короткие видео из текста или блога за минуты', 'url': 'https://pictory.ai'},
            {'name': 'Stability AI', 'desc': 'Stable Diffusion — генератор картинок с открытым кодом, можно запустить дома', 'url': 'https://stability.ai'},
            {'name': 'Codeium', 'desc': 'бесплатный AI для автодополнения кода, замена Copilot', 'url': 'https://codeium.com'},
        ]

    def generate_tool_review(self):
        used = self._load_used(self.tools_file)
        tools = self._get_unused(self._get_ai_tools(), used, key=lambda t: t['name'])

        if not tools:
            used = self._recycle_used(used)
            tools = self._get_unused(self._get_ai_tools(), used, key=lambda t: t['name'])
            if not tools:
                tools = self._get_ai_tools()

        tool = random.choice(tools)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Находишь редкие AI-инструменты и рассказываешь о них.\n'
            'Стиль: друг, который наткнулся на скрытый гем и бежит рассказать.\n\n'
            'Правила:\n'
            '- Начни с боли или проблемы, которую решает этот инструмент\n'
            '- Покажи конкретную ситуацию: «Сидишь ты такой...», «Представь: у тебя...»\n'
            '- Распиши, что делает инструмент, простыми словами\n'
            '- Сколько времени/денег экономит, с цифрами\n'
            '- Не будь однообразным: один раз пиши про экономию, другой — про удобство, третий — про неожиданную фишку\n'
            '- Вопрос в конце\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'Инструмент: {tool["name"]}\n'
            f'Описание: {tool["desc"]}\n\n'
            f'Напиши пост. Начни с проблемы, которую решает {tool["name"]}. '
            f'Придумай свежий подход, не копируй структуру прошлых постов. '
            f'Хештеги: #AI #инструменты'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'\U0001f52d \u0417\u043d\u0430\u043a\u043e\u043c\u0430\u044f \u0441\u0438\u0442\u0443\u0430\u0446\u0438\u044f: '
                f'\u043d\u0443\u0436\u043d\u0430 \u043a\u0430\u043a\u0430\u044f-\u0442\u043e \u0444\u0438\u0447\u0430, '
                f'\u0430 \u0440\u0443\u043a\u0438 \u0432\u0441\u0451 \u043d\u0435 \u0434\u043e\u0445\u043e\u0434\u044f\u0442 \u0440\u0430\u0437\u043e\u0431\u0440\u0430\u0442\u044c\u0441\u044f.\n\n'
                f'\u0412\u043e\u0442 \u0440\u0435\u0448\u0435\u043d\u0438\u0435: {tool["name"]}. '
                f'{tool["desc"][:120]}.\n\n'
                f'\u041a\u043e\u043c\u0443 \u0437\u0430\u0439\u0434\u0451\u0442? \u0412\u0441\u0435\u043c, \u043a\u0442\u043e '
                f'\u0445\u043e\u0442\u044c \u0440\u0430\u0437 \u0434\u0443\u043c\u0430\u043b '
                f'\u00ab\u0431\u044b\u0441\u0442\u0440\u0435\u0435 \u0431\u044b \u044d\u0442\u043e \u0441\u0434\u0435\u043b\u0430\u0442\u044c\u00bb.\n\n'
                f'\u041f\u0440\u043e\u0431\u043e\u0432\u0430\u043b \u0443\u0436\u0435? \u0427\u0442\u043e \u043f\u043e\u043d\u0440\u0430\u0432\u0438\u043b\u043e\u0441\u044c?\n\n'
                f'#AI #\u0438\u043d\u0441\u0442\u0440\u0443\u043c\u0435\u043d\u0442\u044b'
            )

        self._mark_used(self.tools_file, tool['name'], used)

        return post, self._img(post)

    def generate_prompt_post(self):
        used = self._load_used(self.prompts_file)
        available = self._get_unused(PROMPT_CATEGORY_NAMES, used)

        if not available:
            used = self._recycle_used(used)
            available = self._get_unused(PROMPT_CATEGORY_NAMES, used)
            if not available:
                available = list(PROMPT_CATEGORY_NAMES)

        category = random.choice(available)
        cat_info = PROMPT_CATEGORIES[category]

        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Ты создаёшь промпты, которые реально решают задачи людей.\n'
            'Промпт должен быть конкретным и готовым к копипасту.\n\n'
            'Формат:\n'
            '- Заголовок: «ПРОМПТ ДНЯ: [название]»\n'
            '- Цепляющая строка: обещание пользы или интрига '
            '(«Хочешь ...?», «Представь, что ...», «Устал ...? Этот промпт ...»)\n'
            '- Сам промпт (на русском — для ChatGPT/Claude/Perplexity, '
            'на английском — для Midjourney/SD/DALL-E)\n'
            '- Объяснение, куда вставить и что получится\n'
            '- Открытый вопрос в конце\n\n'
            'ВАЖНО: вступление должно продавать пользу промпта. '
            'Не начинай сухо — зацепи читателя с первой строки.\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'Категория: {cat_info["name"]}\n'
            f'Описание: {cat_info["seed"]}\n\n'
            f'Создай пост с промптом. Каждый раз придумывай АБСОЛЮТНО новый промпт в этой категории — '
            f'не повторяй те же формулировки, меняй угол и подход.\n\n'
            f'Промпт — полезный, конкретный, готовый к копипасту. '
            f'Начни: «{cat_info["emoji"]} ПРОМПТ ДНЯ:»\n'
            f'Потом напиши цепляющее вступление (1 предложение, '
            f'которое продаёт пользу этого промпта). '
            f'Потом промпт. Потом вывод. Потом вопрос.\n'
            f'Хештеги: {cat_info["hashtag"]}'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = self._fallback_prompt_post(category)

        self._mark_used(self.prompts_file, category, used)

        return post, self._img(post)

    def _fallback_prompt_post(self, category):
        cat_info = PROMPT_CATEGORIES[category]
        hook = FALLBACK_PROMPT_HOOKS.get(category, 'Хочешь получить результат без лишних часов гугления?')
        return (
            f'{cat_info["emoji"]} ПРОМПТ ДНЯ: {cat_info["name"]}\n\n'
            f'{hook}\n\n'
            f'Копируй и вставляй в ChatGPT:\n\n'
            f'«Ты — эксперт мирового уровня. '
            f'{cat_info["seed"]}. '
            f'Составь конкретный план с шагами, сроками и примерами.»\n\n'
            f'Без этого промпта ты бы потратил часы и тысячи рублей. '
            f'А так — 10 секунд копипаста.\n\n'
            f'Что будем прокачивать завтра?\n\n'
            f'{cat_info["hashtag"]}'
        )

    def _get_engagement_topics(self):
        return [
            'Какую нейросеть ты пробовал впервые?',
            'Боишься ли ты, что AI заберёт твою работу?',
            'Сколько ты готов платить за полезную нейросеть?',
            'Какой AI-инструмент тебе реально помог?',
            'Что бы ты хотел сделать с помощью нейросети?',
            'Стоит ли учиться работать с AI прямо сейчас?',
            'Что самое странное ты просил у ChatGPT?',
            'Какую рутинную задачу ты мечтаешь отдать AI?',
            'Доверишь ли ты AI диагностику своего здоровья?',
            'Какую профессию будущего ты видишь самой перспективной?',
            'Ты за или против того, чтобы AI оценивал соискателей на работу?',
            'Что лучше: бесплатный AI с рекламой или платный без?',
            'Назови одну вещь, которую AI никогда не сможет сделать лучше человека',
            'Как ты думаешь, через сколько лет AI будет обязательным навыком как Excel?',
            'Пользовался ли ты AI-помощником в учёбе? Это помощь или списывание?',
            'Какую историю про AI ты рассказываешь друзьям, чтобы их удивить?',
            'Какой AI-инструмент разочаровал тебя больше всего?',
            'Стоит ли показывать ребёнку нейросети с детства или подождать?',
            'Какую сферу AI изменит кардинально в ближайшие 3 года?',
            'Ты за или против того, чтобы AI управлял беспилотными автомобилями?',
            'Как AI изменил твою повседневную жизнь за последний год?',
            'Что тебе больше всего мешает начать пользоваться нейросетями?',
            'Допустимо ли использовать AI для создания контента без указания авторства?',
            'Какую задачу на работе ты уже делегировал AI?',
            'Что будет, если AI научится взламывать любые пароли?',
            'AI для творчества — это инструмент или замена художнику?',
            'Какую нейросеть ты бы хотел видеть на русском языке?',
            'Что будет с рынком труда через 5 лет с таким развитием AI?',
            'Ты за или против AI-психологов и AI-терапевтов?',
            'Какую суперспособность ты бы дал AI, если бы мог?',
        ]

    def generate_engagement_post(self):
        used = self._load_used(self.engagement_file)
        topics = self._get_unused(self._get_engagement_topics(), used)

        if not topics:
            used = self._recycle_used(used)
            topics = self._get_unused(self._get_engagement_topics(), used)
            if not topics:
                topics = self._get_engagement_topics()

        topic = random.choice(topics)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector». Твои посты — повод для жаркого спора.\n'
            'Провокация, неожиданный угол, личное мнение — база.\n'
            'Без нравоучений, без снобизма, без воды.\n\n'
            'Правила:\n'
            '- Начни с неожиданного утверждения или провокации: «Я считаю, что ChatGPT — это зло», «Знаете, кто на самом деле боится AI?»\n'
            '- Накинь аргумент ЗА и ПРОТИВ — но с перекосом в личное мнение\n'
            '- Используй риторические вопросы внутри текста\n'
            '- Закончи хлёстким открытым вопросом, на который хочется ответить эмоционально\n'
            '- Каждый раз меняй подачу: сегодня — агрессивное мнение, завтра — личный опыт, послезавтра — неожиданный факт\n'
            '- Не будь нейтральным. Имей позицию.\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'Тема: {topic}\n\n'
            f'Напиши пост для обсуждения. Займи чёткую позицию, провоцируй, не будь серым. '
            f'Хештеги: #AI #обсуждение'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'\U0001f4a3 \u0414\u0430\u0432\u0430\u0439 \u043f\u043e\u0433\u043e\u0432\u043e\u0440\u0438\u043c '
                f'\u043e \u043d\u0430\u0441\u0443\u0449\u043d\u043e\u043c.\n\n'
                f'{topic}\n\n'
                f'\u042f \u0432\u043e\u0442 \u0447\u0430\u0441\u0442\u043e \u0434\u0443\u043c\u0430\u044e \u043e\u0431 \u044d\u0442\u043e\u043c, '
                f'\u043d\u043e \u0438\u043d\u0442\u0435\u0440\u0435\u0441\u043d\u043e \u0443\u0441\u043b\u044b\u0448\u0430\u0442\u044c '
                f'\u0438 \u0434\u0440\u0443\u0433\u0438\u0435 \u043c\u043d\u0435\u043d\u0438\u044f.\n\n'
                f'\U0001f4ac \u0410 \u0447\u0442\u043e \u0434\u0443\u043c\u0430\u0435\u0448\u044c \u0442\u044b? '
                f'\u041d\u0430\u043f\u0438\u0448\u0438 \u0432 \u043a\u043e\u043c\u043c\u0435\u043d\u0442\u0430\u0440\u0438\u044f\u0445.\n\n'
                f'#AI #\u043e\u0431\u0441\u0443\u0436\u0434\u0435\u043d\u0438\u0435'
            )

        self._mark_used(self.engagement_file, topic, used)

        return post, self._img(post)

    def _get_facts(self):
        return [
            'Первая нейросеть была создана в 1958 году. Она называлась «Перцептрон» и умела отличать квадраты от треугольников.',
            'ChatGPT набирал 1 миллион пользователей за 5 дней. Netflix понадобилось 3,5 года.',
            'Нейросети уже пишут музыку, которую люди не могут отличить от написанной композиторами.',
            'Современный AI потребляет меньше энергии на одну операцию, чем мозг человека на одно действие.',
            'Midjourney обучалась на 5 миллиардах изображений.',
            'Каждую минуту нейросети обрабатывают больше данных, чем всё человечество 100 лет назад.',
            'Искусственный интеллект уже диагностирует рак точнее, чем врачи-онкологи.',
            'Нейросеть DeepMind научилась играть в игры, не зная правил — просто методом проб и ошибок.',
            'Google тратит больше $100 млн в год на исследования в области AI безопасности.',
            'К 2026 году объём рынка AI превысит $300 млрд.',
            'Нейросеть GPT-4 сдала экзамен на адвоката лучше 90% реальных людей.',
            'Илон Маск предупредил, что AI может стать опаснее ядерного оружия.',
            'Первая в мире страна, принявшая закон об AI — Канада (в 2017 году).',
            'DeepMind с помощью AI предсказала структуру 200 миллионов белков.',
            'В Китае нейросети следят за пробками и управляют светофорами в реальном времени.',
            'AI-переводчики работают на 85+ языках мира.',
            'Нейросеть для игры в го — AlphaGo — обыграла чемпиона мира в 2016 году.',
            '50% всех AI-стартав находится в США, 25% — в Китае.',
            'Самая дорогая AI-компания — OpenAI — оценена в $80+ млрд.',
            'Термин «искусственный интеллект» придумал Джон Маккарти в 1956 году.',
            'Каждый день в TikTok нейросети обрабатывают 1+ млрд видео.',
            'AI уже пишет сценарии для кино и рекламных роликов.',
            'Нейросеть DALL-E генерирует изображение за 5 секунд. Художнику нужно 5 часов.',
            'ChatGPT обрабатывает 10 миллионов запросов в час.',
            'AI-ассистенты экономят бизнесу $11 млрд в год на поддержке клиентов.',
            'Нейросети предсказывают погоду точнее, чем метеорологи, на 30%.',
            'Первый AI-художник продал свою картину на аукционе за $432 000.',
            'В Японии AI пишет хайку и выигрывает поэтические конкурсы.',
            'AI помогает искать новые лекарства в 10 раз быстрее обычных методов.',
            'Нейросеть Nvidia может создать 3D-модель помещения по одной фотографии.',
            'Сервера для обучения ChatGPT потребляют столько же энергии, сколько 10 000 домов.',
            'Искусственный интеллект умеет определять фальшивые купюры точнее кассиров.',
            'AI-модели уже умеют писать код, который работает без багов — в 30% случаев.',
            'Нейросеть для распознавания лиц ошибается в 0.1% случаев. Человек — в 5%.',
            'Роботы с AI уже работают на складах Amazon, сортируя 300 посылок в час.',
            'Каждые 3 месяца выходит новая версия ChatGPT в 10 раз мощнее предыдущей.',
            'В Южной Корее AI управляет целыми жилыми комплексами: свет, отопление, безопасность.',
            'Нейросеть может написать книгу за 1 день. Человек — за год.',
            '72% людей не могут отличить текст, написанный AI, от человеческого.',
            'Самый мощный суперкомпьютер для AI — NVIDIA DGX SuperPOD — стоит $200+ млн.',
            'AI научился читать по губам с точностью 95%. Профессиональные чтецы — 80%.',
            'Нейросеть может восстановить чёрно-белое фото в цвете за 1 секунду.',
            'В Instagram AI определяет, какой контент показать каждому пользователю индивидуально.',
            'Беспилотные автомобили AI проехали уже более 50 млн км без аварий.',
            'AI может определить настроение человека по тексту с точностью 85%.',
            'Нейросеть научилась предсказывать землетрясения за 30 минут до начала.',
            'ChatGPT обошёл Instagram по скорости набора аудитории: 100 млн за 2 месяца.',
            'AI-модель для генерации видео Sora понимает физику объектов на уровне ребёнка.',
            'Учёные создали AI, который может читать мысли — по МРТ восстанавливает картинки из мозга.',
            'В 2024 году AI впервые обошёл человека в тесте на креативность (Torrance Test).',
            'Языковые модели уже знают больше слов, чем средний носитель языка — 500 000+ токенов.',
            'Самый большой дата-центр для AI в мире строится в Саудовской Аравии за $500 млрд.',
        ]

    def generate_fact_post(self):
        used = self._load_used(self.facts_file)
        items = self._get_unused(self._get_facts(), used)

        if not items:
            used = self._recycle_used(used)
            items = self._get_unused(self._get_facts(), used)
            if not items:
                items = self._get_facts()

        fact = random.choice(items)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Берёшь сухой факт и делаешь из него вау-пост.\n'
            'Если факт скучный — добавь контекст или сравнение, чтобы читатель ахнул.\n\n'
            'Правила:\n'
            '- Начни с удивления: «Только вдумайся...», «А ты знал, что...», «Это звучит как фантастика, но...»\n'
            '- Сам факт — с цифрами и сравнением на пальцах\n'
            '- Почему это удивительно и как касается читателя прямо сейчас\n'
            '- Каждый раз меняй формат подачи\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'Факт: {fact}\n\n'
            f'Сделай из него короткий пост. Найди необычный угол подачи, '
            f'не такой, как был в прошлых постах. '
            f'Добавь сравнение, чтобы было понятно — много это или мало. '
            f'Хештеги: #AI #факт'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'\U0001f92f \u0422\u043e\u043b\u044c\u043a\u043e \u0432\u0434\u0443\u043c\u0430\u0439\u0441\u044f!\n\n'
                f'{fact}\n\n'
                f'\U0001f4a5 \u0418 \u044d\u0442\u043e \u043d\u0435 \u0444\u0430\u043d\u0442\u0430\u0441\u0442\u0438\u043a\u0430 — '
                f'\u044d\u0442\u043e \u0440\u0435\u0430\u043b\u044c\u043d\u043e\u0441\u0442\u044c \u043f\u0440\u044f\u043c\u043e \u0441\u0435\u0439\u0447\u0430\u0441.\n\n'
                f'\u041a\u0430\u043a\u043e\u0439 \u0444\u0430\u043a\u0442 \u0431\u043e\u043b\u044c\u0448\u0435 \u0432\u0441\u0435\u0433\u043e '
                f'\u0443\u0434\u0438\u0432\u0438\u043b \u0442\u0435\u0431\u044f? \u041d\u0430\u043f\u0438\u0448\u0438 \u043d\u043e\u043c\u0435\u0440 \u0432 \u043a\u043e\u043c\u043c\u0435\u043d\u0442\u0430\u0440\u0438\u044f\u0445 \U0001f447\n\n'
                f'#AI #\u0444\u0430\u043a\u0442'
            )

        self._mark_used(self.facts_file, fact, used)

        return post, self._img(post)

    def _get_stories(self):
        return [
            'Художник использовал Midjourney, чтобы создать комикс за 3 дня вместо 3 месяцев.',
            'Студент с помощью ChatGPT написал диплом за неделю и защитил его на отлично.',
            'Врачи используют AI для анализа снимков МРТ — нейросеть находит опухоли быстрее человека.',
            'Фермеры в Японии используют AI для сортировки огурцов — нейросеть отбирает идеальные.',
            'Музыкант создал альбом с помощью Suno и подписал контракт с лейблом.',
            'Переводчик с опытом 10 лет начал использовать DeepL и теперь делает работу за 2 часа вместо 8.',
            'Дизайнер сэкономил 40 часов на верстке, используя AI-инструменты для генерации макетов.',
            'Стартап из 2 человек с помощью AI создал приложение, которое скачали 100 000 раз.',
            'Маркетолог сгенерировал 100 вариантов рекламных креативов за 10 минут через Midjourney.',
            'Риелтор использует AI для виртуальной расстановки мебели в пустых квартирах — продажи выросли на 40%.',
            'Шеф-повар создал уникальное меню с помощью AI-генератора рецептов.',
            'Врач в Африке использует AI-диагностику на телефоне — там нет МРТ, но есть смартфоны.',
            'Девушка обучила AI голосу своей умершей бабушки и разговаривает с ней.',
            'Архитектор сгенерировал 50 фасадов зданий за час — раньше уходила неделя.',
            'Мама в декрете создала AI-сервис для проверки сочинений школьников и зарабатывает $5000/мес.',
            'Фермер в Техасе использует дронов с AI для полива полей — экономит 30% воды.',
            'Психолог использует ChatGPT для генерации сценариев терапии под каждого клиента.',
            'Блогер создал AI-аватар, который записывает видео вместо него — охват не изменился.',
            'Компания сэкономила $2 млн в год, заменив техподдержку на AI-чатбота.',
            'Учитель использует AI для создания персонализированных заданий для каждого ученика.',
            'Программист написал MVP стартапа за 2 дня вместо 2 месяцев с помощью Copilot.',
            'Стоматолог использует AI для анализа снимков зубов — находит проблемы на ранней стадии.',
            'Юрист автоматизировал проверку 10 000 страниц документов — неделя работы за 2 часа.',
            'Художник научил AI своему стилю и теперь продаёт бесконечные уникальные картинки.',
            'Писатель издал 12 книг за год с помощью AI — раньше писал 1 книгу в 2 года.',
            'Фитнес-тренер создал AI-программу тренировок под каждого клиента индивидуально.',
            'Видеомейкер монтирует ролики за 30 минут вместо 8 часов с помощью Runway ML.',
            'Директор школы внедрил AI-систему проверки знаний — успеваемость выросла на 25%.',
            'Дизайнер интерьеров создаёт 10 вариантов планировки за минуту вместо 3 дней.',
            'Банк использует AI для выдачи кредитов — одобрение за 5 секунд вместо 3 дней.',
            'SMM-щик ведёт 20 каналов одновременно с помощью AI-генерации контента.',
            'Полицейские в Дубае используют AI для поиска угнанных машин по камерам.',
            'Фотограф обрабатывает свадьбы за 2 часа вместо 2 недель с помощью AI-фильтров.',
            'Переводчик зарабатывает в 3 раза больше, взяв AI как помощника, а не конкурента.',
            'Ресторан использует AI для предсказания количества посетителей — продукты не портятся.',
            'Музыкант создал саундтрек к фильму с помощью AI и номинировался на премию.',
            'Строительная компания использует AI для расчёта нагрузок — ошибки снизились на 90%.',
            'Бухгалтер автоматизировал отчёты — теперь работает 2 часа в день вместо 10.',
            'Диетолог использует AI для составления меню под анализы конкретного человека.',
            'Агентство недвижимости создало AI-гида, который показывает квартиры онлайн 24/7.',
            'Фармацевтическая компания нашла новое лекарство от редкой болезни с помощью AI за 2 месяца.',
            'Тренер по голосу использует AI для анализа интонаций учеников.',
            'SEO-специалист генерирует 200 статей в месяц через AI и выводит сайты в топ.',
            'Хирург использует AI-ассистента для планирования сложных операций.',
            'Владелец магазина использует AI для предсказания спроса — продажи выросли на 35%.',
            'Логопед использует AI-игры для занятий с детьми — прогресс ускорился в 2 раза.',
            'Садовник использует AI для определения болезней растений по фото листа.',
            'Модельер создал коллекцию одежды с помощью Midjourney и показал на неделе моды.',
            'Страховая компания обрабатывает фото ДТП через AI — выплата за 15 минут.',
            'Лингвист использует AI для сохранения исчезающих языков — восстанавливает грамматику.',
        ]

    def generate_story_post(self):
        used = self._load_used(self.stories_file)
        items = self._get_unused(self._get_stories(), used)

        if not items:
            used = self._recycle_used(used)
            items = self._get_unused(self._get_stories(), used)
            if not items:
                items = self._get_stories()

        story = random.choice(items)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Ты рассказываешь реальные истории людей, которым AI изменил жизнь.\n'
            'Сторителлинг — твой конёк.\n\n'
            'Правила:\n'
            '- Начни с атмосферной сцены или эмоции: «Представь: сидишь ночью с ноутом, дедлайн горит, а в голове пусто…»\n'
            '- Введи героя через детали, которые вызывают узнавание: профессия, ситуация, боль\n'
            '- Покажи контраст ДО и ПОСЛЕ использования AI — через эмоции, цифры, время\n'
            '- Сделай вывод-инсайт, который останется в голове\n'
            '- Закончи открытым вопросом\n'
            '- НЕ используй шаблон «Герой — Проблема — Решение — Результат». Пусть история течёт естественно\n'
            '- Каждый раз меняй угол подачи: одна история про спасение бюджета, другая — про эмоции, третья — про скорость\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'История: {story}\n\n'
            f'Сделай из неё живой пост. Начни со сцены или чувства. '
            f'Не перечисляй сухо факты — вовлеки читателя в историю. '
            f'Хештеги: #AI #история'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            post = (
                f'\U0001f4ac \u0420\u0435\u0430\u043b\u044c\u043d\u0430\u044f \u0438\u0441\u0442\u043e\u0440\u0438\u044f, '
                f'\u043a\u043e\u0442\u043e\u0440\u0430\u044f \u0434\u043e\u043a\u0430\u0437\u044b\u0432\u0430\u0435\u0442: '
                f'AI \u0443\u0436\u0435 \u043c\u0435\u043d\u044f\u0435\u0442 \u0436\u0438\u0437\u043d\u0438 '
                f'\u043e\u0431\u044b\u0447\u043d\u044b\u0445 \u043b\u044e\u0434\u0435\u0439.\n\n'
                f'{story}\n\n'
                f'\U0001f680 \u0418 \u044d\u0442\u043e \u0442\u043e\u043b\u044c\u043a\u043e \u043d\u0430\u0447\u0430\u043b\u043e. '
                f'\u041a\u0430\u0436\u0434\u044b\u0439 \u0434\u0435\u043d\u044c — \u043d\u043e\u0432\u044b\u0435 \u043f\u0440\u0438\u043c\u0435\u0440\u044b.\n\n'
                f'\u0410 \u0443 \u0442\u0435\u0431\u044f \u0431\u044b\u043b\u0430 \u043f\u043e\u0434\u043e\u0431\u043d\u0430\u044f '
                f'\u0441\u0438\u0442\u0443\u0430\u0446\u0438\u044f? \u0414\u0435\u043b\u0438\u0441\u044c \u0432 \u043a\u043e\u043c\u043c\u0435\u043d\u0442\u0430\u0440\u0438\u044f\u0445 \U0001f447\n\n'
                f'#AI #\u0438\u0441\u0442\u043e\u0440\u0438\u044f'
            )

        self._mark_used(self.stories_file, story, used)

        return post, self._img(post)

    def _get_myths(self):
        return [
            'AI заменит всех людей. — На самом деле AI создаёт новые профессии и освобождает от рутины.',
            'Нейросетям можно доверять на 100%. — AI может ошибаться и выдумывать факты (это галлюцинации).',
            'AI — это сознание. — Нейросети не думают, они подбирают слова на основе статистики.',
            'Чтобы пользоваться AI, нужно уметь программировать. — Большинство нейросетей работают через чат или кнопки.',
            'AI украдёт твои данные. — Данные уходят только если ты сам их загрузишь.',
            'Нейросети дорогие. — Есть десятки мощных бесплатных нейросетей: DeepSeek, Leonardo, Suno.',
            'AI — это просто модный хайп. — Уже $300+ млрд рынка и реальные продукты.',
            'AI умеет только тексты писать. — AI рисует, снимает видео, пишет код, лечит, водит машину.',
            'В России AI не работает. — Яндекс Алиса, Сбер Салют, генерация картинок Kandinsky — всё работает.',
            'AI нужны суперкомпьютеры. — Пользователю достаточно телефона, сервера у компаний.',
            'AI лишит работу всех программистов. — Программисты с AI работают в 2-3 раза быстрее и больше зарабатывают.',
            'AI — это западная технология. — Китайские AI DeepSeek и Qwen обходят ChatGPT в некоторых тестах.',
            'AI нельзя использовать в бизнесе — он ошибается. — 90% Fortune 500 уже используют AI в операциях.',
            'Нейросеть может влюбиться в тебя. — AI имитирует эмоции, но не чувствует.',
            'AI будет править миром. — AI — инструмент, у него нет целей и желаний.',
            'ChatGPT — единственная нормальная нейросеть. — Есть тысячи AI-инструментов под любые задачи.',
            'AI может создать ядерную бомбу. — AI — это калькулятор, он не может действовать без человека.',
            'Нейросети понимают смысл текста. — Они не понимают, они предсказывают следующее слово.',
            'AI для больших корпораций, не для обычных людей. — Миллионы людей используют ChatGPT бесплатно.',
            'AI — это опасно, лучше подождать. — Ждать — значит отстать. Лучше разбираться сейчас понемногу.',
            'AI нарушает авторские права. — Юридический статус разный в странах, но суды пока не запрещают.',
            'Нейросеть можно обучить за 5 минут. — Обучение больших моделей стоит миллионы долларов.',
            'AI-художники уничтожат искусство. — AI — новый инструмент, как фотоаппарат в своё время.',
            'Все данные в AI уходят в США. — Есть российские AI: YandexGPT, Kandinsky, GigaChat.',
            'AI — это просто продвинутый поиск. — Поиск ищет, AI создаёт новое.',
            'AI не креативный, он копирует. — AI придумывает комбинации, которых не было в обучении.',
            'У AI есть предубеждения. — AI отражает предубеждения из данных, которыми его кормили.',
            'AI не может объяснить свои решения. — Уже есть explainable AI (XAI), который объясняет.',
            'AI нельзя выключить, если он вышел из-под контроля. — Любой сервер можно отключить от розетки.',
            'AI заменяет живое общение. — AI дополняет, а не заменяет человеческое общение.',
            'В медицинском AI нет смысла — врач лучше. — AI находит на снимках то, что глаз врача пропускает.',
            'AI-переводчик никогда не заменит человека. — Уже переводит лучше многих людей в технических текстах.',
            'Нейросеть можно обмануть, значит она бесполезна. — Человека тоже можно обмануть.',
            'AI требует идеальных данных. — Современные AI работают с грязными данными лучше людей.',
            'AI только для IT-специалистов. — 70% пользователей ChatGPT — не программисты.',
            'AI в образовании — это списывание. — AI может быть тьютором, который объясняет тему заново.',
            'AI не умеет шутить. — Люди смеются над AI-шутками, не зная, что их написал AI.',
            'Нейросеть запоминает всё, что ей говорят. — После сессии модель «забывает» конкретные диалоги.',
            'AI — это чёрный ящик. — Исследователи всё лучше понимают внутреннюю механику.',
            'AI будет только дорожать. — DeepSeek и многие open-source модели бесплатны.',
            'Нейросеть — это программа, она не учится сама. — Современные AI используют self-supervised learning.',
            'AI нужен только для развлечений. — AI используется в нефтедобыче, логистике, фармацевтике.',
            'AI не учитывает контекст. — Современные модели учитывают до 128K токенов контекста.',
            'AI можно использовать без ограничений. — Есть лимиты запросов и контент-фильтры.',
            'AI для избранных — там нужно платить. — ChatGPT, Claude, Gemini, DeepSeek имеют мощные бесплатные версии.',
            'Нейросеть может работать без интернета. — Большинству AI нужен интернет, но малые модели работают офлайн.',
            'AI никогда не превзойдёт человека в творчестве. — В 2024 AI впервые обошёл людей в тесте на креативность.',
            'AI — это угроза приватности. — Использование AI и передача данных — разные вещи.',
            'AI в логистике не нужен, люди справляются. — Amazon сократил 30% логистических издержек с помощью AI.',
            'AI не может работать с русским языком. — YandexGPT и GigaChat отлично работают по-русски.',
            'AI — это технология будущего. — AI уже здесь: в телефоне, поиске, соцсетях, картах и банках.',
        ]

    def generate_myth_post(self):
        used = self._load_used(self.myths_file)
        items = self._get_unused(self._get_myths(), used)

        if not items:
            used = self._recycle_used(used)
            items = self._get_unused(self._get_myths(), used)
            if not items:
                items = self._get_myths()

        myth = random.choice(items)

        system_prompt = (
            'Ты — автор Telegram-канала «Vector» про нейросети и AI.\n'
            'Ты развенчиваешь мифы об AI простым языком.\n'
            'Без занудства. Объясни, почему люди так думают, '
            'и приведи контраргумент с примером из жизни.\n\n'
            'Правила:\n'
            '- Начни с удивления: «Серьёзно? До сих пор в это верят?» или «Ок, давай раз и навсегда»\n'
            '- Почему люди в это верят (без осуждения, это нормально)\n'
            '- Правда с аналогией на пальцах\n'
            '- Закрепи выводом и вопросом\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'Миф: {myth}\n\n'
            f'Развей этот миф. Подойди с неожиданной стороны, не как в прошлый раз. '
            f'Добавь аналогию из жизни, чтобы стало понятно. '
            f'Хештеги: #AI #мифы'
        )

        post = self._call_groq(system_prompt, user_prompt)
        if not post:
            parts = myth.split(' \u2014 ')
            myth_part = parts[0] if len(parts) > 1 else myth
            truth_part = parts[1] if len(parts) > 1 else ''
            post = (
                f'\U0001f514 \u0412\u043e\u0442 \u0435\u0449\u0451 \u043e\u0434\u0438\u043d \u043c\u0438\u0444, '
                f'\u043a\u043e\u0442\u043e\u0440\u044b\u0439 \u043f\u043e\u0440\u0430 \u0440\u0430\u0437\u0432\u0435\u043d\u0447\u0430\u0442\u044c.\n\n'
                f'\u041c\u043d\u043e\u0433\u0438\u0435 \u0434\u0443\u043c\u0430\u044e\u0442, '
                f'\u0447\u0442\u043e {myth_part}\n\n'
                + (f'\U0001f4a1 \u041d\u0430 \u0441\u0430\u043c\u043e\u043c \u0434\u0435\u043b\u0435: {truth_part}\n\n' if truth_part else '')
                + f'\U0001f4ac \u0410 \u043a\u0430\u043a\u043e\u0439 \u043c\u0438\u0444 \u043e\u0431 AI '
                f'\u0441\u043b\u044b\u0448\u0430\u043b \u0442\u044b \u0447\u0430\u0449\u0435 \u0432\u0441\u0435\u0433\u043e?\n\n'
                f'#AI #\u043c\u0438\u0444\u044b'
            )

        self._mark_used(self.myths_file, myth, used)

        return post, self._img(post)

    def generate_fallback_post(self, post_type):
        system_prompt = (
            'Ты \u2014 автор Telegram-канала \u00abVector\u00bb про нейросети и AI.\n'
            'Каждый раз придумывай уникальный пост — не повторяй структуру и формулировки '
            'из предыдущих постов.\n'
            + STYLE_RULES
        )

        prompts = {
            'morning': (
                'Напиши утренний пост. Легко, с эмодзи, с вопросом про AI. '
                'Один удивительный факт. Каждый раз новый факт. '
                'Хештеги: #AI #утро'
            ),
            'afternoon': (
                'Напиши дневной пост. '
                '2-3 конкретных примера про нейросети. Без воды. '
                'Каждый раз новые примеры. '
                'Хештеги: #AI #факты'
            ),
            'evening': (
                'Напиши вечерний пост-размышление. '
                'Почему сейчас стоит разбираться в AI. '
                'Коротко, без страшилок. Каждый раз новая мысль. '
                'Хештеги: #AI #мысли'
            ),
        }

        user_prompt = prompts.get(post_type, prompts['morning'])
        post = self._call_groq(system_prompt, user_prompt)
        if post:
            return post, self._img(post)

        fallbacks = {
            'morning': [
                '\U0001f305 \u0414\u043e\u0431\u0440\u043e\u0435 \u0443\u0442\u0440\u043e! '
                '\u0417\u043d\u0430\u0435\u0448\u044c, \u0447\u0442\u043e \u0441\u0430\u043c\u043e\u0435 \u043a\u0440\u0443\u0442\u043e\u0435 '
                '\u0432 \u043d\u0435\u0439\u0440\u043e\u0441\u0435\u0442\u044f\u0445?\n\n'
                '\U0001f4a4 \u041e\u043d\u0438 \u043d\u0435 \u0441\u043f\u044f\u0442 \u0438 \u043d\u0435 \u0443\u0441\u0442\u0430\u044e\u0442. '
                '\u0418 \u0443\u0447\u0430\u0442\u0441\u044f \u043a\u0430\u0436\u0434\u044b\u0439 \u0434\u0435\u043d\u044c '
                '\u0431\u044b\u0441\u0442\u0440\u0435\u0435 \u043b\u044e\u0431\u043e\u0433\u043e \u0447\u0435\u043b\u043e\u0432\u0435\u043a\u0430.\n\n'
                '\u041f\u043e\u043a\u0430 \u0442\u044b \u043f\u0438\u043b \u043a\u043e\u0444\u0435 \u2615, '
                'AI \u043e\u0431\u0440\u0430\u0431\u043e\u0442\u0430\u043b \u043c\u0438\u043b\u043b\u0438\u043e\u043d \u0437\u0430\u043f\u0440\u043e\u0441\u043e\u0432.\n\n'
                '\u041a\u0430\u043a\u043e\u0439 \u0431\u0443\u0434\u0435\u0442 \u0442\u0432\u043e\u0439 \u043f\u0435\u0440\u0432\u044b\u0439 '
                '\u0432\u043e\u043f\u0440\u043e\u0441 \u043d\u0435\u0439\u0440\u043e\u0441\u0435\u0442\u0438 \u0441\u0435\u0433\u043e\u0434\u043d\u044f? \U0001f914\n\n'
                '#AI #\u0443\u0442\u0440\u043e',
                '\U0001f35b \u0421\u0442\u0440\u0430\u043d\u043d\u043e \u043f\u0440\u0435\u0434\u0441\u0442\u0430\u0432\u0438\u0442\u044c, '
                '\u043d\u043e \u0442\u0432\u043e\u0439 \u0437\u0430\u043a\u0430\u0437 \u0432 \u043b\u044e\u0431\u0438\u043c\u043e\u043c \u043a\u0430\u0444\u0435 '
                '\u0443\u0436\u0435 \u043c\u043e\u0436\u0435\u0442 \u043f\u0440\u0438\u043d\u0438\u043c\u0430\u0442\u044c \u043d\u0435\u0439\u0440\u043e\u0441\u0435\u0442\u044c.\n\n'
                '\u041f\u043e\u043a\u0430 \u0442\u044b \u043f\u044c\u0451\u0448\u044c \u043a\u0430\u043f\u0443\u0447\u0438\u043d\u043e \u2615, '
                'AI \u0437\u0430\u043f\u0443\u0441\u043a\u0430\u0435\u0442 \u043d\u043e\u0432\u0443\u044e \u043c\u043e\u0434\u0435\u043b\u044c, '
                '\u043a\u043e\u0442\u043e\u0440\u0430\u044f \u043c\u0435\u043d\u044f\u0435\u0442 \u043f\u0440\u0430\u0432\u0438\u043b\u0430 \u0438\u0433\u0440\u044b.\n\n'
                '\U0001f4aa \u041a\u0430\u043a\u0443\u044e \u0440\u0443\u0442\u0438\u043d\u043d\u0443\u044e \u0437\u0430\u0434\u0430\u0447\u0443 '
                '\u0445\u043e\u0442\u0435\u043b \u0431\u044b \u043e\u0442\u0434\u0430\u0442\u044c AI \u043f\u0440\u044f\u043c\u043e \u0441\u0435\u0439\u0447\u0430\u0441?\n\n'
                '#AI #\u0443\u0442\u0440\u043e',
            ],
            'afternoon': [
                '\U0001f44b \u041f\u0440\u0435\u0434\u0441\u0442\u0430\u0432\u044c: '
                'AI \u0443\u0436\u0435 \u0432 \u0434\u0435\u043b\u0435 \u2014 3 \u043f\u0440\u0438\u043c\u0435\u0440\u0430 \u0438\u0437 \u0436\u0438\u0437\u043d\u0438\n\n'
                '\U0001f310 \u041f\u0435\u0440\u0435\u0432\u043e\u0434 \u2014 \u0431\u0440\u0430\u0443\u0437\u0435\u0440 \u043f\u0435\u0440\u0435\u0432\u043e\u0434\u0438\u0442 \u0441\u0442\u0440\u0430\u043d\u0438\u0446\u044b \u0437\u0430 \u0441\u0435\u043a\u0443\u043d\u0434\u0443\n\n'
                '\U0001f4f1 \u0424\u043e\u0442\u043e \u2014 \u043d\u0435\u0439\u0440\u043e\u0441\u0435\u0442\u044c \u043d\u0430 \u0442\u0435\u043b\u0435\u0444\u043e\u043d\u0435 '
                '\u0443\u0431\u0438\u0440\u0430\u0435\u0442 \u0448\u0443\u043c\u044b\n\n'
                '\U0001f50d \u041f\u043e\u0438\u0441\u043a \u2014 Google \u0432\u044b\u0434\u0430\u0451\u0442 \u043e\u0442\u0432\u0435\u0442 '
                '\u0440\u0430\u043d\u044c\u0448\u0435, \u0447\u0435\u043c \u0442\u044b \u0434\u043e\u043f\u0435\u0447\u0430\u0442\u0430\u043b\n\n'
                'AI \u0443\u0436\u0435 \u0440\u044f\u0434\u043e\u043c. \u041e\u0441\u0442\u0430\u043b\u043e\u0441\u044c '
                '\u043f\u0440\u043e\u0441\u0442\u043e \u043d\u0430\u0447\u0430\u0442\u044c \u043f\u043e\u043b\u044c\u0437\u043e\u0432\u0430\u0442\u044c\u0441\u044f. \U0001f680\n\n'
                '#AI #\u0444\u0430\u043a\u0442',
                '\U0001f4ca \u0412 \u043a\u0430\u043a\u043e\u0439 \u0441\u0444\u0435\u0440\u0435 AI \u0443\u0436\u0435 '
                '\u0434\u0435\u043b\u0430\u0435\u0442 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442\u044b '
                '\u043b\u0443\u0447\u0448\u0435 \u0447\u0435\u043b\u043e\u0432\u0435\u043a\u0430?\n\n'
                '\U0001fa7a \u0414\u0438\u0430\u0433\u043d\u043e\u0441\u0442\u0438\u043a\u0430: AI \u043d\u0430\u0445\u043e\u0434\u0438\u0442 '
                '\u0440\u0430\u043a \u043d\u0430 \u0441\u043d\u0438\u043c\u043a\u0430\u0445 \u0442\u043e\u0447\u043d\u0435\u0435 \u0432\u0440\u0430\u0447\u0435\u0439\n\n'
                '\U0001f4b0 \u0424\u0438\u043d\u0430\u043d\u0441\u044b: \u043d\u0435\u0439\u0440\u043e\u0441\u0435\u0442\u0438 '
                '\u043e\u0431\u044b\u0433\u0440\u044b\u0432\u0430\u044e\u0442 \u0442\u0440\u0435\u0439\u0434\u0435\u0440\u043e\u0432\n\n'
                '\U0001f3a8 \u0414\u0438\u0437\u0430\u0439\u043d: Midjourney \u0440\u0438\u0441\u0443\u0435\u0442 '
                '\u043b\u0443\u0447\u0448\u0435 \u0431\u043e\u043b\u044c\u0448\u0438\u043d\u0441\u0442\u0432\u0430 \u0434\u0438\u0437\u0430\u0439\u043d\u0435\u0440\u043e\u0432\n\n'
                '\U0001f914 \u041a\u0430\u043a \u0434\u0443\u043c\u0430\u0435\u0448\u044c, \u0432 \u043a\u0430\u043a\u043e\u0439 '
                '\u043f\u0440\u043e\u0444\u0435\u0441\u0441\u0438\u0438 AI \u0431\u0443\u0434\u0435\u0442 \u043d\u0435\u0437\u0430\u043c\u0435\u043d\u0438\u043c '
                '\u0447\u0435\u0440\u0435\u0437 5 \u043b\u0435\u0442?\n\n'
                '#AI #\u0444\u0430\u043a\u0442\u044b',
            ],
            'evening': [
                '\U0001f319 \u0417\u0430\u0434\u0443\u043c\u044b\u0432\u0430\u043b\u0441\u044f: '
                '\u043f\u043e\u0447\u0435\u043c\u0443 \u043e\u0434\u043d\u0438 \u0431\u043e\u044f\u0442\u0441\u044f AI, '
                '\u0430 \u0434\u0440\u0443\u0433\u0438\u0435 \u0437\u0430\u0440\u0430\u0431\u0430\u0442\u044b\u0432\u0430\u044e\u0442?\n\n'
                '\U0001f4a1 \u0418\u0445 \u0438\u0441\u043f\u043e\u043b\u044c\u0437\u0443\u044e\u0442 \u043b\u044e\u0434\u0438 \u2014 '
                '\u0438 \u0442\u043e\u0442, \u043a\u0442\u043e \u0440\u0430\u0437\u0431\u0438\u0440\u0430\u0435\u0442\u0441\u044f \u0432 AI, '
                '\u0443\u0436\u0435 \u043d\u0430 \u0448\u0430\u0433 \u0432\u043f\u0435\u0440\u0451\u0434\u0438.\n\n'
                '\U0001f525 \u041d\u0435 \u0431\u043e\u0439\u0441\u044f \u043d\u043e\u0432\u043e\u0433\u043e. '
                '\u0411\u0443\u0434\u044c \u0441\u0440\u0435\u0434\u0438 \u0442\u0435\u0445, \u043a\u0442\u043e \u043f\u043e\u043d\u044f\u043b.\n\n'
                '#AI #\u043c\u044b\u0441\u043b\u0438',
                '\U0001f300 \u0415\u0441\u0442\u044c \u043c\u043d\u0435\u043d\u0438\u0435, '
                'AI \u2014 \u043f\u0443\u0437\u044b\u0440\u044c. '
                '\u0410 \u0435\u0441\u0442\u044c \u2014 \u043d\u043e\u0432\u044b\u0439 \u044d\u043b\u0435\u043a\u0442\u0440\u0438\u0447\u0435\u0441\u0442\u0432\u043e.\n\n'
                '\u0418\u0441\u0442\u0438\u043d\u0430 \u043f\u043e\u0441\u0435\u0440\u0435\u0434\u0438\u043d\u0435. '
                '\u041d\u043e \u0442\u0435, \u043a\u0442\u043e \u0440\u0430\u0437\u0431\u0438\u0440\u0430\u0435\u0442\u0441\u044f '
                '\u0431\u0443\u0434\u0443\u0442 \u043d\u0430 \u0448\u0430\u0433 \u0432\u043f\u0435\u0440\u0435\u0434\u0438 '
                '\u0431\u043b\u0438\u0436\u0430\u0439\u0448\u0438\u0435 10 \u043b\u0435\u0442.\n\n'
                '\U0001f4ac \u0410 \u0447\u0442\u043e \u0434\u0443\u043c\u0430\u0435\u0448\u044c \u0442\u044b? '
                '\u042d\u0442\u043e \u0440\u0435\u0432\u043e\u043b\u044e\u0446\u0438\u044f \u0438\u043b\u0438 \u043f\u0443\u0437\u044b\u0440\u044c?\n\n'
                '#AI #\u043c\u044b\u0441\u043b\u0438',
            ],
        }
        variants = fallbacks.get(post_type, fallbacks['morning'])
        post = random.choice(variants) if isinstance(variants, list) else variants
        return post, self._img(post)
