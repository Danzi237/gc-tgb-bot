# GlobalCommunity Telegram Bot

Polling-бот для `@GlobalCommunityApp_bot`: по команде `/app` присылает кнопку,
открывающую Telegram Mini App GlobalCommunity
(https://danzi237.github.io/gc-miniapp/).

## Запуск на Railway (бесплатный план)

1. Зайти на [railway.com](https://railway.com) и войти через GitHub (`Danzi237`).
2. **New Project → Deploy from GitHub repo → `Danzi237/gc-tgb-bot`**.
3. В сервисе открыть вкладку **Variables** и добавить:
   - `TG_BOT_TOKEN` = токен бота от BotFather
4. Railway сам запустит `python bot.py` (см. `railway.json`).

Free-план Railway не требует карты: $5 кредитов в месяц, а polling-бот
создаёт исходящий трафик каждые 30 секунд, поэтому сервис не засыпает.

## Локальный запуск

```bash
TG_BOT_TOKEN=123456:ABC... python bot.py
```

Токен также можно положить в файл `tg_bot_token.txt` рядом с `bot.py`
(файл в `.gitignore`).
