# ЛР6. API волонтёрского движения

Организатор добавляет волонтёров, планирует мероприятия, принимает заявки и публикует объявления. Работать можно прямо в [Swagger UI](http://127.0.0.1:8007/swagger/). Данные сохраняются в SQLite. Проект рассчитан на локальный запуск с Python 3.14. Docker не нужен.

## Быстрый запуск в Windows

Скачай проект, распакуй его и открой папку с `manage.py`. Запусти `start.cmd` двойным щелчком. При первой установке нужен интернет. Дождись строки `Starting development server`, оставь окно открытым и перейди на [страницу Swagger](http://127.0.0.1:8007/swagger/). Комбинация Ctrl+C останавливает сервер.

## Те же действия из VS Code

«Файл → Открыть папку» → выбери папку с `manage.py`. В меню «Терминал → Создать терминал» открой PowerShell.

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py shell -c "import demo"
.\.venv\Scripts\python manage.py runserver 127.0.0.1:8007
```

При повторном запуске достаточно последней команды. Для Linux и macOS создай окружение командой `python3 -m venv .venv` и используй `.venv/bin/python` в остальных командах.

## Вход в Swagger

1. Открой `login.txt` рядом с `manage.py`. Команда `import demo` при первом запуске создаёт обычного пользователя student и записывает готовый JSON с его случайным паролем. Пароль у каждой новой копии свой. Не отправляй этот файл другим людям.
2. Открой **Вход → POST /api/token/ → Try it out**. Замени весь пример в Request body содержимым `login.txt` и нажми **Execute**.
3. В разделе **Server response → Response body** найди `access`. Скопируй только значение между кавычками. Не бери `refresh`.
4. Нажми **Authorize** вверху. Вставь значение в Value без кавычек и без слова Bearer. Нажми **Authorize → Close**. Swagger добавит заголовок `Authorization: Bearer <access>` сам.
5. Проверь **GET /api/volunteers/ → Try it out → Execute**. Код 200 означает успех. До входа этот же запрос возвращает 401. После перезагрузки вкладки токен нужно вставить снова.

Срок действия access составляет 30 минут. Чтобы получить новый, отправь `{"refresh":"значение refresh"}` в `POST /api/token/refresh/`. В окне Authorize выйди через Logout и вставь новый access. Также можно повторить вход.

Публично доступны документация, [схема OpenAPI](http://127.0.0.1:8007/api/schema/) и операции получения и обновления токенов. Все данные требуют JWT. У всех вошедших пользователей одинаковые права на записи. Это учебный сервер с DEBUG, запускай его локально.

## Пример работы

Выполни POST по очереди через Try it out. Для каждой строки вставляй только JSON из правой колонки. В двух последних запросах подставь реальные `id` из первых двух ответов.

| Адрес | Тело запроса |
| --- | --- |
| `/api/volunteers/` | `{"name":"Ольга","email":"olga@example.org"}` |
| `/api/events/` | `{"title":"Уборка берега","date":"2027-05-15","place":"У главного моста"}` |
| `/api/signups/` | `{"volunteer":1,"event":1}` |
| `/api/announcements/` | `{"event":1,"text":"Сбор в 10 утра. Перчатки выдадим на месте."}` |

Во всех четырёх разделах действуют одинаковые правила.

| Операция | Пример | Ответ |
| --- | --- | --- |
| Создать | `POST /api/events/` | 201 и объект с id |
| Прочитать список | `GET /api/events/?page=1` | 200 и до пяти записей |
| Получить одну запись | `GET /api/events/1/` | 200 и объект |
| Заменить все поля | `PUT /api/events/1/` со всеми полями мероприятия | 200 |
| Изменить одно поле | `PATCH /api/events/1/` с `{"place":"У фонтана"}` | 200 |
| Удалить | `DELETE /api/events/1/` | 204 без тела |

Список содержит `count` (всего записей), `next` и `previous` (ссылки на соседние страницы) и `results` (данные страницы). Создай шесть мероприятий и перейди на `?page=2`. При отсутствии второй страницы будет 404. Порядок записей определяется по id.

Повторная почта или повторная заявка того же человека на то же мероприятие дают 400. Удаление мероприятия удаляет его заявки и объявления. Волонтёры сохраняются. Удаление волонтёра удаляет его заявки.

## Запрос из React или Vue

Передай в функцию значение access, полученное при входе. Разрешены адреса localhost и 127.0.0.1 на портах 5173 и 3000 по HTTP. Для другого адреса добавь его в `CORS_ALLOWED_ORIGINS` в `config/settings.py`.

```js
async function loadEvents(access) {
  const response = await fetch("http://127.0.0.1:8007/api/events/", {
    headers: { Authorization: "Bearer " + access }
  })
  if (!response.ok) throw new Error("Код HTTP " + response.status)
  const page = await response.json()
  return page.results
}
```

## Проверка из терминала

```powershell
.\.venv\Scripts\python manage.py check
.\.venv\Scripts\python manage.py test
.\.venv\Scripts\python manage.py spectacular --validate --fail-on-warn --file schema.yml
```

Тесты используют отдельную временную базу. Если потерял `login.txt`, задай новый пароль через `.\.venv\Scripts\python manage.py changepassword student` и введи в Swagger JSON с username и новым password. Файл автоматически не обновится. Служебные файлы `.secret_key`, `db.sqlite3`, `login.txt` и окружение исключены из Git.
