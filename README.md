# Vector — Telegram канал про AI и нейросети

Автоматический бот для публикации контента в Telegram-канале.

## Как настроить

### 1. Подготовка аккаунтов

1. **Telegram канал** — создай канал `@the_vector_ai`
2. **Telegram бот** — напиши @BotFather → `/newbot` → получи токен
3. **Groq API** — зарегистрируйся на console.groq.com → API Keys → Create API Key (бесплатно, без карты)
4. **Pexels API** — зарегистрируйся на pexels.com/api → получи API Key (бесплатно, для картинок к постам)
5. **GitHub** — создай аккаунт на github.com если нет
6. **Telegram ID** — напиши @userinfobot → получи свой числовой ID → добавь в GitHub Secrets

### 2. Добавить бота в канал

- Зайди в настройки канала → Администраторы → Добавить
- Найди своего бота по username
- Выдай права: публикация сообщений

### 3. Настройка репозитория

```bash
git init
git add .
git commit -m "initial commit"
git remote add origin https://github.com/твой-юзер/vector-bot.git
git push -u origin main
```

### 4. Secrets в GitHub

Зайди в Settings → Secrets and variables → Actions → New secret:

| Secret | Значение |
|---|---|
| `TELEGRAM_TOKEN` | токен бота от @BotFather |
| `CHANNEL_ID` | `@the_vector_ai` |
| `GROQ_API_KEY` | ключ от console.groq.com |
| `PEXELS_API_KEY` | ключ от pexels.com/api |
| `ADMIN_TELEGRAM_ID` | твой числовой ID от @userinfobot |

### 5. Проверка

В GitHub Actions вручную запусти любой workflow (Morning/Afternoon/Evening) — пост должен уйти в канал.

## Интерактивный бот

Можно писать боту в ЛС и он опубликует пост в канал.

**Команды:**
- `/news` — пост из свежих новостей AI
- `/tool` — обзор AI-инструмента
- `/engage` — пост для обсуждения
- `/post <текст>` — опубликовать свой текст
- Просто отправь текст — бот предложит опубликовать

**Запуск:**

Локально (компьютер должен быть включён):
```bash
pip install -r requirements.txt
python bot.py
```

Или через GitHub Actions (максимум 6ч):
- Открой Actions → Run Bot → Run workflow

## Деплой на Render (24/7, бесплатно)

Бот работает круглосуточно на Render.com. Бесплатный тир держит приложение 24/7, если его регулярно пинговать.

### 1. Зарегистрируйся на Render

Перейди на [render.com](https://render.com) → Sign Up → через GitHub (одной кнопкой)

### 2. Создай Web Service

1. В дашборде Render → **New +** → **Web Service**
2. Нажми **Connect a repository** → выбери `rasskaz11/vector-bot`
3. Настройки:
   - **Name**: `vector-bot`
   - **Region**: `Frankfurt (EU)` (ближе всего к России)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python bot.py`
   - **Instance Type**: **Free**
4. Нажми **Add Environment Variables** и добавь все секреты:

| Key | Value |
|---|---|
| `TELEGRAM_TOKEN` | твой токен бота |
| `CHANNEL_ID` | `@the_vector_ai` |
| `GROQ_API_KEY` | твой Groq ключ |
| `PEXELS_API_KEY` | твой Pexels ключ |
| `ADMIN_TELEGRAM_ID` | твой Telegram ID |
| `PORT` | `8080` |

5. Нажми **Create Web Service**

### 3. Не даём Render уснуть (важно!)

Render бесплатный тир выключает сервис через 15 минут бездействия. Чтобы бот жил 24/7:

1. Зайди на [cron-job.org](https://cron-job.org) → Sign Up (бесплатно)
2. Создай Cronjob:
   - **URL**: `https://vector-bot.onrender.com` (адрес твоего Render сервиса)
   - **Schedule**: `Every 5 minutes`
3. Сохрани

Всё ✅ Через 5-10 минут бот оживёт и будет работать 24/7.

### 4. Команды в Telegram

После деплоя пиши боту в ЛС команды:
- `/news` — пост из новостей
- `/tool` — обзор редкой нейросети
- `/engage` — пост для обсуждения
- `/schedule 15:00 news` — запланировать на 15:00
- `/schedule 18.04 10:30 tool` — запланировать на дату

## Расписание (МСК)

- **09:00** — новость дня (простым языком)
- **14:00** — обзор AI-инструмента (для новичков)
- **20:00** — вовлекающий пост / обсуждение

К каждому посту добавляется тематическое изображение (через Pexels API).

## Структура проекта

```
vector-bot/
├── .github/workflows/
│   ├── morning.yml
│   ├── afternoon.yml
│   ├── evening.yml
│   └── intro.yml
├── src/
│   ├── config.py
│   ├── news_parser.py
│   ├── content_engine.py
│   └── poster.py
├── data/
│   ├── posted_news.json
│   ├── used_tools.json
│   └── used_engagement.json
├── main.py
├── requirements.txt
└── .env.example
```
