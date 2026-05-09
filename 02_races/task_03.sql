-- =========================================================
-- БД 2. Задача 3.
-- Классы с наименьшей средней позицией; вывести каждый
-- автомобиль из этих классов, плюс страну и общее число гонок класса.
-- =========================================================

WITH class_avg AS (
    SELECT c.class                AS car_class,
           AVG(r.position)        AS class_avg_pos,
           COUNT(*)               AS total_races
    FROM   Cars    c
    JOIN   Results r ON r.car = c.name
    GROUP  BY c.class
),
target AS (
    SELECT car_class, total_races
    FROM   class_avg
    WHERE  class_avg_pos = (SELECT MIN(class_avg_pos) FROM class_avg)
)
SELECT c.name                                   AS car_name,
       c.class                                  AS car_class,
       CAST(AVG(r.position) AS NUMERIC(10,4))   AS average_position,
       COUNT(*)                                 AS race_count,
       cls.country                              AS car_country,
       t.total_races                            AS total_races
FROM   Cars    c
JOIN   Results r   ON r.car   = c.name
JOIN   Classes cls ON cls.class = c.class
JOIN   target  t   ON t.car_class = c.class
GROUP  BY c.name, c.class, cls.country, t.total_races
ORDER  BY average_position, car_name;
