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

        queries_to_try = [query]
        fallback_queries = [
            'artificial intelligence', 'technology innovation',
            'neural network', 'digital future', 'tech abstract',
        ]
        queries_to_try.extend(fallback_queries)

        for q in queries_to_try:
            try:
                headers = {'Authorization': self.pexels_key}
                params = {
                    'query': q,
                    'per_page': 5,
                    'orientation': 'landscape',
                }
                resp = requests.get(
                    'https://api.pexels.com/v1/search',
                    headers=headers,
                    params=params,
                    timeout=10,
                )
                resp.raise_for_status()
                data = resp.json()
                photos = data.get('photos', [])
                if photos:
                    index = random.randint(0, min(len(photos) - 1, 4))
                    return photos[index]['src']['large']
            except Exception as e:
                print(f'Pexels error for "{q}": {e}')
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
                    retry_after = resp.json().get('parameters', {}).get('retry_after', 5)
                    time.sleep(retry_after)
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
            'caption': text,
            'parse_mode': 'HTML',
        }
        for attempt in range(3):
            try:
                resp = requests.post(url, json=payload, timeout=20)
                if resp.status_code == 429:
                    retry_after = resp.json().get('parameters', {}).get('retry_after', 5)
                    time.sleep(retry_after)
                    continue
                if resp.status_code == 400 and 'caption is too long' in resp.text:
                    return self._send_text(text)
                resp.raise_for_status()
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
            image_url = image_query if image_query.startswith('http') else self._fetch_image(image_query)
            if image_url:
                if len(text) <= 900:
                    return self._send_with_image(text, image_url)
        return self._send_text(text)

    _CHAR_BLOCKLIST = re.compile(
        '['
        '\u4e00-\u9fff'   # CJK
        '\u3400-\u4dbf'   # CJK ext A
        '\uf900-\ufaff'   # CJK compat
        '\u3000-\u303f'   # CJK punct
        '\uff00-\uffef'   # fullwidth forms
        '\uac00-\ud7af'   # Hangul
        '\u0e00-\u0e7f'   # Thai
        '\u0600-\u06ff'   # Arabic
        '\u0590-\u05ff'   # Hebrew
        ']'
    )

    _EMOJI_PATTERN = re.compile(
        '['
        '\U0001F600-\U0001F64F'
        '\U0001F300-\U0001F5FF'
        '\U0001F680-\U0001F6FF'
        '\U0001F1E0-\U0001F1FF'
        '\U00002702-\U000027B0'
        '\U000024C2-\U0001F251'
        '\U0001F900-\U0001F9FF'
        '\U0001FA00-\U0001FA6F'
        '\U0001FA70-\U0001FAFF'
        '\U00002600-\U000026FF'
        '\U0000FE00-\U0000FE0F'
        ']'
    )

    _EMOJI_FALLBACKS = [
        '\U0001f525', '\U0001f680', '\U0001f4a1', '\U0001f92f', '\U0001f60f',
        '\U0001f916', '\U0001f4a5', '\U0001f426', '\u2615', '\U0001f389',
        '\U0001f44d', '\U0001f91d', '\U0001f4aa', '\U0001f4ac', '\U0001f640',
        '\U0001f63b', '\U0001f31f', '\U0001f4a3',
    ]

    def _format(self, text):
        text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
        text = re.sub(r'__(.+?)__', r'<u>\1</u>', text)
        text = self._CHAR_BLOCKLIST.sub('', text)
        text = self._ensure_emoji(text)
        return text

    @staticmethod
    def _ensure_emoji(text):
        matches = TelegramPoster._EMOJI_PATTERN.findall(text)
        if len(matches) < 2:
            pool = list(TelegramPoster._EMOJI_FALLBACKS)
            random.shuffle(pool)
            needed = 2 - len(matches)
            text = ' '.join(pool[:needed]) + ' ' + text
        return text
