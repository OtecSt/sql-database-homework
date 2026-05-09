# Домашнее задание по дисциплине «Базы данных» (МИФИ, магистратура «Разработка ПО»)

## Цель

Повторение основ работы с реляционными БД на языке SQL: создание схем,
наполнение данными, выборки и агрегации, рекурсивные запросы.

## Состав

Задание состоит из 13 задач, распределённых по 4 базам данных. Итог — 50 баллов.

| Папка             | БД                       | Задач | Баллы |
|-------------------|--------------------------|-------|-------|
| `01_vehicles/`    | Транспортные средства     | 2     | 6     |
| `02_races/`       | Автомобильные гонки       | 5     | 20    |
| `03_hotels/`      | Бронирование отелей       | 3     | 12    |
| `04_orgstruct/`   | Структура организации     | 3     | 12    |
| `_verify/`        | Скрипты автопроверки      | —     | —     |

## Диалект и окружение

Решения написаны под **PostgreSQL 17**. Использованы PG-специфичные конструкции:

- `STRING_AGG(... ORDER BY ...)` — конкатенация с порядком,
- `BOOL_OR(...)` — агрегатная булева функция,
- `WITH RECURSIVE` — рекурсивные CTE (БД 4),
- `NULLS LAST` в `ORDER BY` (БД 1, задача 2),
- `CAST(... AS NUMERIC(10,4))` — фиксированное форматирование агрегатов.

В нескольких местах сортировка по строкам приведена к регистронезависимой через
`LOWER(...)`, чтобы результат не зависел от локали инстанса.

## Структура каждой папки БД

```
NN_<db_name>/
├── schema_postgres.sql   — DROP IF EXISTS + CREATE TABLE (идемпотентно)
├── data.sql              — INSERT тестовых данных
├── task_01.sql           — решение задачи 1
├── task_02.sql           — решение задачи 2
└── ...                   — task_NN.sql по числу задач БД
```

## Запуск (PostgreSQL 17 + psql / PgAdmin 4)

1. Создать пустую БД, например `vehicles`:
   ```sql
   CREATE DATABASE vehicles;
   ```
2. Подключиться к БД и выполнить скрипты по очереди:
   ```bash
   psql -h localhost -U postgres -d vehicles -f 01_vehicles/schema_postgres.sql
   psql -h localhost -U postgres -d vehicles -f 01_vehicles/data.sql
   psql -h localhost -U postgres -d vehicles -f 01_vehicles/task_01.sql
   psql -h localhost -U postgres -d vehicles -f 01_vehicles/task_02.sql
   ```
3. Аналогично для оставшихся БД (`races`, `hotels`, `orgstruct`).

В PgAdmin 4: открыть **Query Tool** на нужной БД, выполнить
`schema_postgres.sql`, затем `data.sql`, затем поочерёдно файлы задач.

Скрипты `schema_postgres.sql` начинаются с `DROP TABLE IF EXISTS ... CASCADE`,
поэтому могут прогоняться повторно без ручной очистки.

## Автопроверка

В папке `_verify/` лежат скрипты на Python (sqlite3 из stdlib), которые
поднимают логическую копию каждой БД в SQLite, прогоняют адаптированные
запросы и сравнивают результат с эталонным выводом из условия задания.

Запуск:
```bash
python3 _verify/verify_01_vehicles.py
python3 _verify/verify_02_races.py
python3 _verify/verify_03_hotels.py
python3 _verify/verify_04_orgstruct.py
```

Каждый скрипт печатает по каждой задаче `MATCH` или `MISMATCH` и финальный
вердикт `ALL OK` / `FAIL`. На момент сдачи — все 13 задач отдают `MATCH`.

> Эти скрипты служат только инструментом разработчика. Сдаваемое решение —
> файлы `task_NN.sql` в PostgreSQL-диалекте.

## Принятые допущения

1. **БД 3, задача 2.** Поле `total_spent` рассчитано как `SUM(Room.price)`
   по бронированиям, **без** умножения на число ночей. Эталон (Bob = 820,
   Ethan = 850) сходится только в этой интерпретации.
2. **БД 2, задача 5.** Колонка `low_position_count` названа в условии
   обманчиво: фактическое значение — общее число автомобилей класса
   (а не только тех, что имеют avg > 3.0). Реализация воспроизводит цифры
   эталона.
3. **БД 2, задача 1.** При равенстве средней позиции вторичная сортировка
   по году выпуска по возрастанию — это совпадает с порядком в эталоне
   (Ferrari 2019 → Ford 2020 при avg=1.0; Toyota 2021 → Mercedes 2022 при
   avg=2.0).
4. **БД 3, задача 3.** Категория «Средний» включает диапазон `175 <= avg <= 300`
   включительно (Hotel 6 «Lakeside Lodge» с avg=280 попадает в Средний).

## Схемы БД

### Vehicle
`Vehicle` (maker, model, type) ←—— `Car` / `Motorcycle` / `Bicycle` (через model).

### Races
`Classes` (class, type, country, ...) ←—— `Cars` (name, class, year)
`Races` (name, date), `Results` (car ↔ Cars, race ↔ Races, position).

### Hotels
`Hotel` (id, name, location) ←—— `Room` (id, ID_hotel, type, price, capacity)
`Customer` (id, name, email, phone), `Booking` (id, ID_room, ID_customer, dates).

### Org structure
`Departments`, `Roles`, `Employees` (с `ManagerID` → `Employees.EmployeeID`),
`Projects` (привязка к Departments), `Tasks` (привязка к Employees и Projects).
