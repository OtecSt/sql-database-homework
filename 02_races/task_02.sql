-- =========================================================
-- БД 2. Задача 2.
-- Один автомобиль с наименьшей средней позицией среди всех.
-- При равенстве — первый по алфавиту по имени автомобиля.
-- =========================================================

SELECT c.name                                  AS car_name,
       c.class                                 AS car_class,
       CAST(AVG(r.position) AS NUMERIC(10,4))  AS average_position,
       COUNT(*)                                AS race_count,
       cls.country                             AS car_country
FROM   Cars    c
JOIN   Results r   ON r.car   = c.name
JOIN   Classes cls ON cls.class = c.class
GROUP  BY c.name, c.class, cls.country
ORDER  BY average_position ASC, car_name ASC
LIMIT  1;
