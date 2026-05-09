-- =========================================================
-- БД 3. Задача 2.
-- Пересечение двух множеств клиентов:
--   q1: > 2 бронирований И > 1 уникального отеля.
--   q2: суммарные траты > 500 USD.
-- ВАЖНО: total_spent = SUM(price), без умножения на число ночей,
-- т.к. эталонный вывод (Bob = 820, Ethan = 850) сходится только так.
-- Сортировка: по total_spent по возрастанию.
-- =========================================================

WITH per_customer AS (
    SELECT  b.ID_customer,
            cu.name,
            COUNT(*)                       AS total_bookings,
            COUNT(DISTINCT r.ID_hotel)     AS unique_hotels,
            SUM(r.price)                   AS total_spent
    FROM    Booking  b
    JOIN    Customer cu ON cu.ID_customer = b.ID_customer
    JOIN    Room     r  ON r.ID_room      = b.ID_room
    GROUP   BY b.ID_customer, cu.name
),
q1 AS (
    SELECT ID_customer, name, total_bookings, unique_hotels, total_spent
    FROM   per_customer
    WHERE  total_bookings > 2
      AND  unique_hotels  > 1
),
q2 AS (
    SELECT ID_customer, name, total_spent, total_bookings
    FROM   per_customer
    WHERE  total_spent > 500
)
SELECT  q1.ID_customer,
        q1.name,
        q1.total_bookings,
        q1.total_spent,
        q1.unique_hotels
FROM    q1
JOIN    q2 ON q2.ID_customer = q1.ID_customer
ORDER   BY q1.total_spent ASC;
