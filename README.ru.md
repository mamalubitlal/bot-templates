# Готовые шаблоны ботов: Telegram (aiogram 3) и Discord (discord.py)

Два маленьких рабочих бота и один сервер вебхука. Каждый — один файл. Без базы данных, без фреймворка, без тестов.

Они здесь потому, что почти все жалобы «бот не отвечает» сводятся к пяти ошибкам в настройке. В этих шаблонах настройка уже верная:

- токен читается из переменной окружения, а не вставлен в код
- бот Discord просит только те intents, которые использует
- сервер вебхука отвечает `200` сразу и ничего не делает в обработчике
- с одним токеном работает один процесс, поэтому 409 Conflict не бывает

## Что внутри

| Путь | Что это |
| --- | --- |
| `telegram/bot.py` | Бот-эхо на aiogram 3, polling или вебхук |
| `telegram/set_webhook.py` | Одна команда, чтобы указать Telegram ваш адрес HTTPS |
| `telegram/welcome_bot.py` | Бот приветствия для групп: здоровается с новыми участниками, текст через `/setwelcome`, только stdlib |
| `telegram/hello_bot.py` | Бот-эхо без установки: только стандартная библиотека, `/start` и любой текст, понятные строки в логе про плохой токен (401) и две копии бота (409) |
| `telegram/menu_bot.py` | Бот с меню из кнопок и маленьким хранилищем в sqlite: `/note`, `/notes`, `/clear`, всплывающие ответы на кнопки, только стандартная библиотека |
| `discord/bot.py` | Бот Discord на discord.py, отвечает на команду и на одно слово |
| `webhook/server.py` | Маленький сервер aiohttp, который отвечает `200` и работает после ответа |
| `deploy/botslots.service` | Юнит systemd, чтобы бот перезапускался после падения и перезагрузки |

## Telegram

```bash
cd telegram
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export BOT_TOKEN="123456789:AAH..."   # из @BotFather
python bot.py                          # polling, домен не нужен
```

С вебхуком вместо polling:

```bash
export WEBHOOK_URL="https://example.com/webhook"
python bot.py
python set_webhook.py                  # зарегистрирует адрес в Telegram
```

Не запускайте polling и вебхук одновременно. Иначе Telegram отвечает `409 Conflict: terminated by other getUpdates request`, и две копии бота делят одни сообщения.

Ничего ставить не нужно, без venv и `pip`: `telegram/hello_bot.py` работает на системном `python3` и использует только стандартную библиотеку. Он отвечает на `/start` и повторяет любой текст, а в логе словами пишет, что значит 401 (плохой токен) и 409 (две копии бота).

```bash
export BOT_TOKEN="123456789:AAH..."
python3 telegram/hello_bot.py
```

## Кнопки и маленькое хранилище: `menu_bot.py`

```bash
export BOT_TOKEN="123456789:AAH..."
python3 telegram/menu_bot.py
```

Отправьте `/start` и получите две кнопки. Одна отвечает всплывающим окном, вторая молча. `/note купить хлеб` сохраняет строку в `menu_bot.sqlite3` рядом с файлом, `/notes` показывает её, `/clear` удаляет. Тоже только стандартная библиотека.

Правило про кнопки: на каждое нажатие нужен вызов `answerCallbackQuery`, иначе на телефоне кнопка крутится бесконечно. В шаблоне вызов есть для каждой кнопки, включая неизвестную.

## Discord

```bash
cd discord
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export DISCORD_TOKEN="..."             # Developer Portal, Bot, Reset Token
python bot.py
```

В Developer Portal включите **Message Content Intent** только если бот читает сообщения. Бот, который просит выключенный intent, сразу уходит в офлайн с кодом `4014`.

## Где это держать

На ноутбуке бот останавливается, когда ноутбук закрывают. На сервере тот же файл работает под systemd:

```
cp deploy/botslots.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now botslots
journalctl -u botslots -f
```

Если свой сервер держать не хочется, шаблоны без изменений работают на панели для ботов: слот, лог в браузере, кнопка перезапуска: [chator.space](https://chator.space/?utm_source=github&utm_medium=readme&utm_campaign=bot-templates). Бесплатный слот — 128 МБ, один слот, 9 часов в день в три окна (02:00–05:00, 09:00–12:00, 17:00–20:00 UTC), карта не нужна. Готовые боты без кода есть в магазине: [chator.space/ru/store](https://chator.space/ru/store?utm_source=github&utm_medium=readme&utm_campaign=bot-templates).

## Когда что-то сломалось

Бесплатно, без регистрации, ничего не загружается на сервер:

- [Починить бота по симптому](https://chator.space/ru/fix): 115 симптомов, первый шаг к каждому
- [Проверка темы Mini App](https://chator.space/ru/tools/minitheme): цвета из themeParams, живой пример и CSS-переменные
- [Разбор кодов ошибок](https://chator.space/ru/tools/errors): ошибки Telegram, Discord и aiogram, 20 записей
- [Проверка токена Telegram](https://chator.space/ru/tools/token): жив ли токен и куда идут обновления
- [Проверка токена Discord](https://chator.space/ru/tools/discord-token): имя бота, id и ссылка-приглашение
- [Проверка адреса вебхука](https://chator.space/ru/tools/http): один POST, код ответа и время
- [Проверка JSON](https://chator.space/ru/tools/json): точная строка и колонка первой ошибки
- [Оплата через СБП из российского банка](https://chator.space/ru/help/runbook-sbp): перевод по шагам, что указать как номер перевода и что делать, если деньги ушли, а счёт ещё «ожидает»

Новые заметки: [что хостинг Telegram-бота обязан делать и восемь вопросов до оплаты](https://chator.space/ru/blog/telegram-bot-hosting?utm_source=github&utm_medium=readme&utm_campaign=bot-templates), [счёт истёк, а покупатель не узнал](https://dev.to/mamalubitlal/your-invoice-expired-and-nobody-told-the-customer-5aee), утечка на оплате, два письма и одна функция-страж, скрипт перезапускал выключенный юнит; [HTTPS для вебхука, certbot и продление](https://chator.space/ru/blog/bot-certbot); [502 у вебхука](https://chator.space/ru/blog/bot-502); [traceback в логе](https://chator.space/ru/blog/bot-traceback); [следить снаружи](https://chator.space/ru/blog/bot-uptime-monitor); [состояние после перезапуска](https://chator.space/ru/blog/bot-state-restart); [стек через py-spy](https://chator.space/ru/blog/bot-pyspy); [два ответа](https://chator.space/ru/blog/bot-double-answer); [переменные окружения](https://chator.space/ru/blog/bot-env-file); [потерянные сообщения](https://chator.space/ru/blog/bot-lost-updates); [медленный первый ответ](https://chator.space/ru/blog/bot-cold-start); [расписание: cron и timer](https://chator.space/ru/blog/bot-cron).

Полные разборы в заметках: [chator.space/ru/blog](https://chator.space/ru/blog). English README: [README.md](README.md).

## Лицензия

MIT. Копируйте файлы и меняйте под себя.
