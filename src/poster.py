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
                    return self._send_long_post(text, image_url)
                resp.raise_for_status()
                return True
            except Exception as e:
                print(f'Error sending photo (attempt {attempt+1}): {e}')
                if attempt < 2:
                    time.sleep(2)
        return self._send_long_post(text, image_url)

    def _send_long_post(self, text, image_url):
        caption = text[:300] + '...' if len(text) > 300 else text
        hashtag_line = ''
        for line in text.split('\n'):
            if line.strip().startswith('#'):
                hashtag_line = line.strip()
                break
        if hashtag_line:
            caption = caption.rsplit('\n\n', 1)[0] if '\n\n' in caption else caption

        photo_url = f'{self.api_url}/sendPhoto'
        photo_payload = {
            'chat_id': self.channel_id,
            'photo': image_url,
            'caption': caption,
            'parse_mode': 'HTML',
        }
        try:
            resp = requests.post(photo_url, json=photo_payload, timeout=20)
            if resp.status_code == 429:
                time.sleep(resp.json().get('parameters', {}).get('retry_after', 5))
            else:
                resp.raise_for_status()
        except Exception:
            return self._send_text(text)

        remaining = text
        if caption.endswith('...'):
            remaining = text[len(caption) - 3:]
        elif caption in text:
            remaining = text[len(caption):].strip()
            if not remaining:
                return True

        url = f'{self.api_url}/sendMessage'
        payload = {
            'chat_id': self.channel_id,
            'text': remaining,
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
                print(f'Error sending remaining text (attempt {attempt+1}): {e}')
                if attempt < 2:
                    time.sleep(2)
        return False

    def _ensure_hashtag_format(self, text):
        lines = text.split('\n')
        result = []
        for i, line in enumerate(lines):
            if line.strip().startswith('#') and i > 0 and lines[i-1].strip() != '':
                result.append('')
            result.append(line)
        return '\n'.join(result)

    def send(self, text, image_query=None):
        if not text:
            return False
        text = self._format(text)
        text = self._ensure_hashtag_format(text)
        if image_query:
            image_url = image_query if image_query.startswith('http') else self._fetch_image(image_query)
            if image_url:
                if len(text) <= 1000:
                    return self._send_with_image(text, image_url)
                return self._send_long_post(text, image_url)
        return self._send_text(text)

    def _format(self, text):
        text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
        text = re.sub(r'__(.+?)__', r'<u>\1</u>', text)
        return text
