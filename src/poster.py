import requests
import time
import random
import re

class TelegramPoster:
    def __init__(self, config):
        self.token = config.telegram_token
        self.channel_id = config.channel_id
        self.api_url = f'https://api.telegram.org/bot{self.token}'
        self.pexels_key = config.pexels_api_key

    def _fetch_image(self, query):
        if not self.pexels_key:
            return None
        try:
            headers = {'Authorization': self.pexels_key}
            params = {'query': query, 'per_page': 1, 'orientation': 'landscape'}
            resp = requests.get(
                'https://api.pexels.com/v1/search',
                headers=headers,
                params=params,
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()
            if data.get('photos'):
                return data['photos'][0]['src']['large']
        except Exception as e:
            print(f'Pexels error: {e}')
        return None

    def _send_text(self, text):
        url = f'{self.api_url}/sendMessage'
        payload = {
            'chat_id': self.channel_id,
            'text': text,
            'parse_mode': 'HTML',
        }
        for attempt in range(3):
            try:
                resp = requests.post(url, json=payload, timeout=10)
                if resp.status_code == 429:
                    time.sleep(resp.json().get('parameters', {}).get('retry_after', 5))
                    continue
                resp.raise_for_status()
                return True
            except Exception as e:
                print(f'Error sending text (attempt {attempt+1}): {e}')
                if attempt < 2:
                    time.sleep(2)
        return False

    def _send_with_image(self, text, image_url):
        url = f'{self.api_url}/sendPhoto'
        payload = {
            'chat_id': self.channel_id,
            'photo': image_url,
            'caption': text[:1024],
            'parse_mode': 'HTML',
        }
        for attempt in range(3):
            try:
                resp = requests.post(url, json=payload, timeout=15)
                if resp.status_code == 429:
                    time.sleep(resp.json().get('parameters', {}).get('retry_after', 5))
                    continue
                resp.raise_for_status()
                if len(text) > 1024:
                    time.sleep(0.5)
                    self._send_text(text[1024:])
                return True
            except Exception as e:
                print(f'Error sending photo (attempt {attempt+1}): {e}')
                if attempt < 2:
                    time.sleep(2)
        return self._send_text(text)

    def send(self, text, image_query=None):
        if not text:
            return False
        text = self._format(text)
        if image_query:
            image_url = self._fetch_image(image_query)
            if image_url:
                return self._send_with_image(text, image_url)
        return self._send_text(text)

    def _format(self, text):
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
        text = re.sub(r'__(.+?)__', r'<u>\1</u>', text)
        return text
