import os

class Config:
    def __init__(self):
        self.telegram_token = os.environ['TELEGRAM_TOKEN']
        self.channel_id = os.environ['CHANNEL_ID']
        self.groq_api_key = os.environ.get('GROQ_API_KEY', '')
        self.pexels_api_key = os.environ.get('PEXELS_API_KEY', '')
        self.admin_telegram_id = os.environ.get('ADMIN_TELEGRAM_ID', '')

        self.rss_feeds = [
            'https://habr.com/ru/rss/hub/ai/',
            'https://habr.com/ru/rss/hub/machine_learning/',
            'https://vc.ru/rss',
            'https://www.reddit.com/r/artificial/.rss',
        ]

        self.groq_model = 'llama-3.3-70b-versatile'
        self.groq_api_url = 'https://api.groq.com/openai/v1/chat/completions'
        self.pexels_api_url = 'https://api.pexels.com/v1/search'

        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
