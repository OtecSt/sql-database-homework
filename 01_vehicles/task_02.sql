-- =========================================================
-- БД 1. Задача 2.
-- Объединённый список ТС из трёх таблиц по фильтрам:
--   Car        : horsepower > 150, engine_capacity < 3,   price < 35 000
--   Motorcycle : horsepower > 150, engine_capacity < 1.5, price < 20 000
--   Bicycle    : gear_count > 18, price < 4 000 (horsepower и engine_capacity = NULL)
-- Сортировка по мощности по убыванию; велосипеды (NULL) внизу.
-- =========================================================

SELECT v.maker,
       v.model,
       c.horsepower,
       c.engine_capacity,
       'Car'::VARCHAR AS vehicle_type
FROM   Car c
JOIN   Vehicle v ON v.model = c.model
WHERE  c.horsepower      > 150
  AND  c.engine_capacity < 3
  AND  c.price           < 35000

UNION ALL

SELECT v.maker,
       v.model,
       m.horsepower,
       m.engine_capacity,
       'Motorcycle'::VARCHAR AS vehicle_type
FROM   Motorcycle m
JOIN   Vehicle v ON v.model = m.model
WHERE  m.horsepower      > 150
  AND  m.engine_capacity < 1.5
  AND  m.price           < 20000

UNION ALL

SELECT v.maker,
       v.model,
       NULL::INT          AS horsepower,
       NULL::DECIMAL(4,2) AS engine_capacity,
       'Bicycle'::VARCHAR AS vehicle_type
FROM   Bicycle b
JOIN   Vehicle v ON v.model = b.model
WHERE  b.gear_count > 18
  AND  b.price      < 4000

ORDER BY horsepower DESC NULLS LAST;
