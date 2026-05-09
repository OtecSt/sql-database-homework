-- =========================================================
-- БД 2. Задача 4.
-- Автомобили со средней позицией СТРОГО МЕНЬШЕ, чем средняя
-- позиция всех автомобилей в их классе. В классе должно быть
-- минимум два автомобиля.
-- Сортировка: по классу, затем по средней позиции по возрастанию.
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
           AVG(average_position) AS class_avg_avg,
           COUNT(*)              AS car_count
    FROM   car_avg
    GROUP  BY car_class
)
SELECT ca.car_name,
       ca.car_class,
       ca.average_position,
       ca.race_count,
       cls.country AS car_country
FROM   car_avg     ca
JOIN   class_stats cs  ON cs.car_class = ca.car_class
JOIN   Classes     cls ON cls.class    = ca.car_class
WHERE  cs.car_count >= 2
  AND  ca.average_position < cs.class_avg_avg
ORDER  BY LOWER(ca.car_class) ASC, ca.average_position ASC;
