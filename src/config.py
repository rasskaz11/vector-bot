import os

class Config:
    def __init__(self):
        self.telegram_token = os.environ['TELEGRAM_TOKEN']
        self.channel_id = os.environ['CHANNEL_ID']
        self.deepseek_api_key = os.environ['DEEPSEEK_API_KEY']

        self.rss_feeds = [
            'https://habr.com/ru/rss/hub/ai/',
            'https://habr.com/ru/rss/hub/machine_learning/',
            'https://vc.ru/rss',
            'https://www.reddit.com/r/artificial/.rss',
        ]

        self.deepseek_model = 'deepseek-chat'
        self.deepseek_api_url = 'https://api.deepseek.com/v1/chat/completions'

        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
