-- =========================================================
-- БД 2. Задача 1.
-- В каждом классе — автомобиль с наименьшей средней позицией;
-- для каждого: класс, средняя позиция, число гонок.
-- Результат отсортирован по средней позиции по возрастанию.
-- =========================================================

WITH car_stats AS (
    SELECT c.name                                AS car_name,
           c.class                               AS car_class,
           c.year                                AS car_year,
           CAST(AVG(r.position) AS NUMERIC(10,4)) AS average_position,
           COUNT(*)                              AS race_count
    FROM   Cars    c
    JOIN   Results r ON r.car = c.name
    GROUP  BY c.name, c.class, c.year
),
ranked AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY car_class
                              ORDER BY average_position, car_name) AS rn
    FROM   car_stats
)
SELECT car_name, car_class, average_position, race_count
FROM   ranked
WHERE  rn = 1
ORDER  BY average_position ASC, car_year ASC, car_name ASC;
