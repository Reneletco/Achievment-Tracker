# Achievement Tracker

Веб-сервис для учёта студенческих достижений.  
Студент подаёт заявку на достижение, администратор её проверяет и начисляет баллы.

## Технологии

- Python 3.14
- FastAPI - веб-фреймворк
- SQLite - база данных
- sqlite3 - работа с БД
- Bootstrap 5 - вёрстка
- Open-Meteo API - погода в Уфе в правом верхнем углу

## Структура проекта

```
Achievment-Tracker/
app/
   main.py                # FastAPI-приложение
   db.py                  # работа с SQLite, импорт CSV, генерация ID
   index.html             # вся веб-страница
data/
   users.csv              # исходные пользователи
   achievements.csv       # исходные достижения
README.md
```

## Запуск

```bash
pip install -r requirements.txt
cd app
uvicorn main:app --reload
```

Открыть: http://127.0.0.1:8000/  
Swagger: http://127.0.0.1:8000/docs

При первом запуске таблицы создаются автоматически.  
Чтобы загрузить данные из CSV - нажать «Импортировать» на странице.

## Роли

### Студент
- Вход по ID или регистрация
- Просмотр своих достижений и суммы баллов
- Подача заявки на достижение (статус `pending`)

### Администратор
- Просмотр всех заявок с фильтром по статусу
- Проверка заявки: одобрить / отклонить / на доработку, начисление баллов
- Статистика, поиск пользователя, список всех пользователей
- Импорт CSV

## Структура данных

### Таблица `users`

| Поле | Тип | Описание |
|------|-----|----------|
| `user_id` | TEXT PK | ID пользователя, формат `U0001` |
| `role` | TEXT | `admin` / `teacher` / `employer` / `student` |
| `last_name` | TEXT | Фамилия |
| `first_name` | TEXT | Имя |
| `middle_name` | TEXT | Отчество |
| `email` | TEXT | Email |
| `faculty` | TEXT | Факультет |
| `department` | TEXT | Кафедра |
| `direction` | TEXT | Направление подготовки |
| `group_code` | TEXT | Код группы (например `ПИ-23-1`) |
| `course` | INTEGER | Курс |
| `admission_year` | INTEGER | Год поступления |
| `gpa` | REAL | Средний балл |
| `position` | TEXT | Должность (для преподавателей/работодателей) |
| `company` | TEXT | Компания (для работодателей) |
| `industry` | TEXT | Отрасль |
| `website` | TEXT | Сайт |
| `research_interests` | TEXT | Научные интересы (через `;`) |
| `registration_date` | TEXT | Дата регистрации `YYYY-MM-DD` |
| `is_active` | INTEGER | `1` - активен, `0` - неактивен |

### Таблица `achievements`

| Поле | Тип | Описание |
|------|-----|----------|
| `achievement_id` | TEXT PK | ID заявки, формат `A00001`, генерируется автоматически |
| `student_id` | TEXT FK | ID студента (`users.user_id`) |
| `category` | TEXT | `science` / `olympiad` / `sports` / `creativity` / `volunteering` / `certificate` / `internship` |
| `level` | TEXT | `university` / `regional` / `national` / `international` |
| `title` | TEXT | Название достижения |
| `description` | TEXT | Описание |
| `achievement_date` | TEXT | Дата достижения `YYYY-MM-DD` |
| `created_at` | TEXT | Дата создания заявки |
| `status` | TEXT | `pending` / `approved` / `rejected` / `revision` / `draft` |
| `reviewed_by` | TEXT | ID проверяющего |
| `reviewed_at` | TEXT | Дата проверки |
| `reviewer_comment` | TEXT | Комментарий проверяющего |
| `points` | INTEGER | Начисленные баллы |
| `proof_file` | TEXT | Путь к подтверждающему файлу |

## API

### Пользователи
- `GET /users` - список (фильтры: `role`, `faculty`, `is_active`)
- `GET /users/{user_id}` - один пользователь
- `POST /users` - создать (ID генерируется, если не передан)
- `DELETE /users/{user_id}` - удалить

### Достижения
- `GET /achievements` - список (фильтры: `student_id`, `category`, `status`, `level`)
- `GET /achievements/{achievement_id}` - одна заявка
- `POST /achievements` - создать (ID генерируется автоматически)
- `PUT /achievements/{achievement_id}/review` - проверить (`status`, `reviewed_by`, `points`, `reviewer_comment`)
- `DELETE /achievements/{achievement_id}` - удалить

### Прочее
- `GET /users/{user_id}/achievements` - достижения студента
- `GET /users/{user_id}/points` - сумма баллов по одобренным
- `GET /stats/achievements` - статистика по статусам
- `POST /import` - импорт CSV в БД
- `GET /` - HTML-страница

## Логика работы

1. Студент регистрируется или входит по ID.
2. Подаёт заявку → создаётся запись со статусом `pending`, ID генерируется (`A00158`).
3. Администратор видит заявку в списке, кликает по ней - данные подставляются в форму проверки.
4. Выбирает действие: одобрить (с баллами), отклонить или на доработку.
5. При одобрении баллы суммируются в `GET /users/{id}/points`.