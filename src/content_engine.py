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
    'AI meeting assistant',
    'email marketing automation',
    'AI photography editing',
    'social media analytics',
    'AI sports analytics',
    'document scanning ocr',
    'AI HR recruiting',
    'inventory management robot',
    'AI book writing',
    'video surveillance analytics',
    'AI email writing',
    'AI data visualization',
    'music production studio',
    'real estate virtual tour',
    'AI language learning',
    'AI interior design',
    'seo tools technology',
    'AI resume builder',
    'AI contract analysis',
    'supply chain robot',
    'AI sentiment analysis',
    'AI personal assistant',
    'AI fitness tracking',
    'AI stock market analysis',
    'AI interview practice',
    'website builder AI',
    'AI flight price prediction',
    'AI recipe generator',
    'smart home automation',
    'AI job search',
    'AI presentation designer',
    'AI meme generator',
    'AI dream interpretation',
    'AI joke generator',
    'AI logo maker',
    'AI video game design',
    'AI news summarization',
    'AI document generator',
    'AI image upscaler',
    'AI background remover',
    'AI color palette generator',
    'AI font pairing',
    'AI user testing',
    'AI form builder',
    'AI chatbot customer service',
    'AI speech to text',
    'AI text to speech',
    'AI noise removal',
    'AI video subtitles',
    'AI audio transcription',
    'AI meeting notes',
    'AI project management',
    'AI social media scheduler',
    'AI website chatbot',
    'AI knowledge base',
]

STYLE_RULES = (
    'Стиль поста:\n'
    '1. Начни с 2-3 эмодзи + короткого хука (вопрос, интрига, боль, провокация)\n'
    '2. Короткие абзацы (1-2 предложения). Пустая строка между ними\n'
    '3. Цифры, имена, конкретика. Никакой воды и общих фраз\n'
    '4. Пиши как другу: «представь», «ты замечал?», «сорян, но», «давай честно»\n'
    '5. Контент для обычного человека. Никакой IT-специфики, бизнес-жаргона, '
    'нишевых тем. Только то, что понятно и нужно каждому\n'
    '6. Делай остро, иногда провокационно. Задевай за живое. '
    'Пусть читатель спорит или соглашается — главное не проходит мимо\n'
    '7. В конце — открытый вопрос, на который хочется ответить\n'
    '8. Хештеги через пустую строку после текста. Коротко, 2-3 штуки\n'
    '9. Каждый раз меняй структуру: сегодня список, завтра вопрос-ответ, '
    'послезавтра личный опыт\n'
    '10. Никаких звёздочек, маркдауна, HTML — только чистый текст'
)

FALLBACK_PROMPT_HOOKS = {
    'chatgpt_writing': 'Мечтаешь о путешествии, но бюджет не резиновый? '
        'ChatGPT спланирует поездку так, что сэкономишь 50% и увидишь всё самое крутое.',
    'chatgpt_code': 'Чувствуешь, что застрял в карьере и не знаешь, куда расти? '
        'ChatGPT составит пошаговый план до следующего уровня без выгорания.',
    'midjourney': 'Отправлял резюме в 50 компаний и тишина? '
        'AI напишет сопроводительное, которое пройдёт любой скрининг.',
    'stable_diffusion': 'Хочешь привести тело в форму, но нет денег на тренера и зал? '
        'ChatGPT составит программу тренировок для дома без инвентаря.',
    'chatgpt_business': 'Хочешь устроить свидание, чтобы о тебе вспоминали неделями? '
        'ChatGPT придумает сценарий, от которого у любого потеплеет на душе.',
    'perplexity': 'Нужно быстро разобраться в теме, а гугл только путает? '
        'Perplexity проведёт исследование уровня докторской за один вечер.',
    'chatgpt_design': 'Мечтаешь перепланировать квартиру, но дизайнер дорого? '
        'ChatGPT придумает планировку, зонирование и цветовую схему.',
    'dalle': 'Тревога не даёт спать, а к психологу идти страшно? '
        'AI проведёт сессию КПТ-терапии прямо в чате.',
    'chatgpt_productivity': 'Постоянно прокрастинируешь и ничего не успеваешь? '
        'ChatGPT выстроит систему, чтобы делать в 2 раза больше за половину времени.',
    'claude': 'Голова ломается, что подарить близкому человеку? '
        'Claude подберёт идею, которая попадёт в самое сердце.',
}

class ContentEngine:
    def __init__(self, config):
        self.config = config
        self.tools_file = os.path.join(config.data_dir, 'used_tools.json')
        self.facts_file = os.path.join(config.data_dir, 'used_facts.json')
        self.myths_file = os.path.join(config.data_dir, 'used_myths.json')
        self.prompts_file = os.path.join(config.data_dir, 'used_prompts.json')
        self.images_file = os.path.join(config.data_dir, 'used_images.json')
        self._ensure_files()

    def _ensure_files(self):
        for fp in [self.tools_file, self.facts_file, self.myths_file, self.prompts_file, self.images_file]:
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
        used = self._load_json(self.images_file)

        if post_context and self.config.groq_api_key:
            try:
                prompt = (
                    'Ты — помощник для подбора поисковых запросов к картинкам на Pexels.\n'
                    'Напиши ОДИН короткий запрос на английском (3-6 слов) для поиска '
                    'изображения, которое идеально подойдёт к этому посту.\n'
                    'Не повторяй запросы, которые уже использовались.\n'
                    'Только запрос, без кавычек, точек и лишнего текста.'
                )
                query = self._call_groq(prompt, post_context, max_tokens=50, temperature=0.7)
                if query and len(query) < 100 and query not in used:
                    used.append(query)
                    self._save_json(self.images_file, used)
                    return query
            except Exception:
                pass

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
            'Ты — автор канала «Vector» про AI для обычных людей.\n'
            'Твоя задача: взять новость и объяснить, как это касается '
            'каждого прямо сейчас. Никакой IT-специфики.\n\n'
            f'Источник: {source}\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'Новость: {news_item["title"]}\n'
            f'Подробнее: {news_item["summary"]}\n\n'
            f'Напиши пост. Зацепи с первой строки — используй «{hook}» или свою идею. '
            f'Если новость нишевая — найди в ней то, что касается каждого. '
            f'Объясни простыми словами, почему это круто. Сравни с чем-то из жизни. '
            f'Упомяни {source} по ходу дела. '
            f'Закончи вопросом. Хештеги: #AI #новости'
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
            'Ты — автор канала «Vector». Нашёл AI-инструмент, который '
            'решает реальную проблему обычного человека. '
            'Никакой рекламы, только польза.\n\n'
            + STYLE_RULES
        )
        user_prompt = (
            f'Инструмент: {tool["name"]}\n'
            f'Что делает: {tool["desc"]}\n\n'
            f'Напиши пост. Начни с проблемы, знакомой каждому: '
            f'«Сидишь ты такой, надо X, а времени нет». '
            f'Проблема должна быть из жизни — учёба, работа, отношения, '
            f'деньги, здоровье, быт, хобби. Никакой IT-специфики. '
            f'Потом — решение: «Вот {tool["name"]} — он делает Y за секунду». '
            f'Сколько экономит (время/деньги/нервы). '
            f'Закончи вопросом. Хештеги: #AI #инструменты'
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

        system_prompt = STYLE_RULES

        user_prompt = (
            f'Категория: {cat_info["name"]}\n'
            f'Что нужно: {cat_info["seed"]}\n\n'
            f'Напиши пост с промптом для обычного человека. '
            f'Начни с «{cat_info["emoji"]} ПРОМПТ ДНЯ: [название]». '
            f'Потом 1 строка — почему это нужно в быту/жизни. '
            f'Потом промпт (готовый к копипасту). '
            f'Потом что получится и как это упростит жизнь. '
            f'Потом вопрос. '
            f'Не повторяй промпты из прошлых постов. '
            f'Никаких нишевых бизнес-тем. Только то, что нужно каждому. '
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

        system_prompt = STYLE_RULES

        user_prompt = (
            f'Факт: {fact}\n\n'
            f'Сделай из него короткий пост-удивление. '
            f'Начни с «Только вдумайся...» или «А ты знал, что...». '
            f'Добавь сравнение, чтобы читатель ахнул. '
            f'Объясни, почему это касается его прямо сейчас. '
            f'Сделай провокационно — заставь читателя усомниться в том, '
            f'что он знал. '
            f'Закончи вопросом. Хештеги: #AI #факт'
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

        system_prompt = STYLE_RULES

        user_prompt = (
            f'Миф: {myth}\n\n'
            f'Развей миф. Начни жёстко: «Серьёзно? До сих пор?» или «Давай раз и навсегда». '
            f'Объясни, почему люди так думают (без осуждения). '
            f'Дай правду с аналогией из жизни, чтобы было понятно каждому. '
            f'Сделай провокационно — пусть читателю станет неудобно, '
            f'что он тоже так думал. '
            f'Закончи вопросом. Хештеги: #AI #мифы'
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
        system_prompt = STYLE_RULES

        prompts = {
            'morning': (
                'Напиши утренний пост. '
                'Один удивительный факт про AI. '
                'Начни с «Доброе утро!» + эмодзи. '
                'Закончи вопросом. '
                'Хештеги: #AI #утро'
            ),
            'afternoon': (
                'Напиши дневной пост. '
                '2-3 конкретных примера, где AI уже работает. '
                'Начни с интриги. Без воды. '
                'Закончи вопросом. '
                'Хештеги: #AI #факты'
            ),
            'evening': (
                'Напиши вечерний пост-мысль. '
                'Коротко: почему сейчас стоит разбираться в AI. '
                'Без страшилок. Без воды. '
                'Закончи вопросом. '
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
