-- =========================================================
-- БД 1. Задача 1.
-- Найти производителей и модели спортивных мотоциклов с
-- мощностью > 150 л.с. и ценой < 20 000 USD,
-- отсортировать по мощности по убыванию.
-- =========================================================

SELECT v.maker,
       v.model
FROM   Motorcycle m
JOIN   Vehicle    v ON v.model = m.model
WHERE  m.horsepower > 150
  AND  m.price      < 20000
  AND  m.type       = 'Sport'
ORDER  BY m.horsepower DESC;
