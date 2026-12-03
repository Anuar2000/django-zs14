# 14-ЗС · Жоба дерекқорын бұлтқа көшіру және LLM-мен байланыстыру

Студент: Жоламанов Әнуар, КН23.01 · N = 7 → **k = 7 mod 3 = 1**

| Нұсқа талабы | Жобада |
|---|---|
| Бұлттық ДҚ | Aiven PostgreSQL (+ pgvector кеңейтімі) |
| ЖИ функциясы | мәтіннен SQL: `/report/` беті (12-ЗС жобасы) |
| Қосымша талап | `shop_reader` рөлі, DROP тесті |
| Кэш | Upstash Redis |

## Не өзгерді (12-ЗС-пен салыстырғанда)

- `reports/settings.py` — SQLite орнына бұлттағы PostgreSQL: `default` (негізгі), `readonly` (`shop_reader`), `local` (ескі SQLite, тек көшіру үшін). `SECRET_KEY` те `.env`-ке шықты.
- `shop/guard.py` — `run_readonly()` SQL-ді `shop_reader` рөлімен орындайды.
- `shop/cache.py` — Redis кэші: сұрақ → хэш → дайын SQL.
- `shop/prompts.py`, `schema.py`, `golden.json` — SQLite синтаксисі PostgreSQL-ға ауыстырылды.
- `shop/migrations/0002_vector.py` — pgvector кеңейтімі.
- Жаңа командалар: `setup_reader`, `counts`, `droptest`, `measure`, `backup`, `cost`.

## Іске қосу

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # мәндерін толтыру
```

| Кілт | Не |
|---|---|
| `DATABASE_URL` | Aiven: `postgres://avnadmin:***@HOST:PORT/defaultdb?sslmode=require` |
| `READONLY_DATABASE_URL` | сол хост, пайдаланушы `shop_reader` |
| `TEST_DATABASE_URL` | сол хост, `shop_restore` ДҚ (көшірмені тексеру) |
| `REDIS_URL` | Upstash: `rediss://default:***@HOST:6379` |
| `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` | LLM API (Groq) |
| `PG_BIN` | `pg_dump.exe` жатқан папка |

## Қадамдар

```
python manage.py migrate                                  # 2) схема + pgvector бұлтқа
python manage.py setup_reader                             # shop_reader: тек SELECT, 5 с
python manage.py dumpdata shop --database local -o data.json
python manage.py loaddata data.json                       # 3) деректер бұлтқа
python manage.py counts                                   # жолдар саны: локалды / бұлт
python manage.py droptest                                 # 4) DROP, DELETE тесті
python manage.py runserver                                # http://127.0.0.1:8000/report/
python manage.py measure                                  # 5) кэшсіз / кэшпен
python manage.py backup                                   # 6) pg_dump → pg_restore → тексеру
python manage.py cost                                     # көлем және айлық шығын
```

## Нәтижелер

Әр қадамның шығысы `results/` папкасында: `1_migrate` … `8_cost`.

## Екі қорғаныс

1. Кодта: `validate_sql()` — тек бір SELECT, рұқсат етілген кестелер, LIMIT.
2. ДҚ-да: `shop_reader` рөлінде тек `SELECT` құқығы бар және `statement_timeout = 5s`. LLM `DROP TABLE` жазып, код тексеруі өткізіп жіберсе де, ДҚ орындамайды.

## Көшірмеге не кіреді

Тек PostgreSQL (`pg_dump`). Redis — кэш, жоғалса LLM қайта толтырады.
