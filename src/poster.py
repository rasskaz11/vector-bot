import requests
import time

class TelegramPoster:
    def __init__(self, config):
        self.token = config.telegram_token
        self.channel_id = config.channel_id
        self.api_url = f'https://api.telegram.org/bot{self.token}'

    def send(self, text):
        if not text:
            print('No text to send')
            return False

        url = f'{self.api_url}/sendMessage'
        payload = {
            'chat_id': self.channel_id,
            'text': text,
            'parse_mode': 'HTML',
        }

        max_retries = 3
        for attempt in range(max_retries):
            try:
                resp = requests.post(url, json=payload, timeout=10)
                if resp.status_code == 429:
                    retry_after = resp.json().get('parameters', {}).get('retry_after', 5)
                    print(f'Rate limited, waiting {retry_after}s...')
                    time.sleep(retry_after)
                    continue
                resp.raise_for_status()
                print(f'Post sent: {text[:50]}...')
                return True
            except Exception as e:
                print(f'Error (attempt {attempt+1}/{max_retries}): {e}')
                if attempt < max_retries - 1:
                    time.sleep(2)
        return False
