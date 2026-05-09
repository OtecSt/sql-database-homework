-- =========================================================
-- БД 2. Задача 5.
-- Автомобили с низкой средней позицией (avg > 3.0); для каждого
-- выводим класс, страну, общее число гонок в классе и количество
-- автомобилей класса (low_position_count).
-- Сортировка: по low_position_count по убыванию (классы с большим
-- числом автомобилей идут первыми).
-- =========================================================

WITH car_avg AS (
    SELECT c.name                                  AS car_name,
           c.class                                 AS car_class,
           CAST(AVG(r.position) AS NUMERIC(10,4))  AS average_position,
           COUNT(*)                                AS race_count
    FROM   Cars    c
    JOIN   Results r ON r.car = c.name
    GROUP  BY c.name, c.class
),
class_stats AS (
    SELECT car_class,
           COUNT(*)            AS car_count,    -- автомобилей в классе
           SUM(race_count)     AS total_races   -- всего гонок в классе
    FROM   car_avg
    GROUP  BY car_class
)
SELECT ca.car_name,
       ca.car_class,
       ca.average_position,
       ca.race_count,
       cls.country         AS car_country,
       cs.total_races      AS total_races,
       cs.car_count        AS low_position_count
FROM   car_avg     ca
JOIN   class_stats cs  ON cs.car_class = ca.car_class
JOIN   Classes     cls ON cls.class    = ca.car_class
WHERE  ca.average_position > 3.0
ORDER  BY low_position_count DESC, ca.car_name ASC;
