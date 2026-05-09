-- =========================================================
-- БД 3. Задача 1.
-- Клиенты с более чем двумя бронированиями в РАЗНЫХ отелях.
-- Для каждого: имя, email, телефон, всего бронирований,
-- список отелей через запятую, средняя длительность пребывания (дней).
-- Сортировка: по числу бронирований по убыванию.
-- =========================================================

SELECT  c.name,
        c.email,
        c.phone,
        COUNT(*)                                                    AS total_bookings,
        STRING_AGG(DISTINCT h.name, ', ' ORDER BY h.name)           AS hotels,
        CAST(AVG(b.check_out_date - b.check_in_date) AS NUMERIC(10,4)) AS avg_stay_days
FROM    Booking  b
JOIN    Customer c ON c.ID_customer = b.ID_customer
JOIN    Room     r ON r.ID_room     = b.ID_room
JOIN    Hotel    h ON h.ID_hotel    = r.ID_hotel
GROUP   BY c.ID_customer, c.name, c.email, c.phone
HAVING  COUNT(*)                  > 2
   AND  COUNT(DISTINCT h.ID_hotel) > 1
ORDER   BY total_bookings DESC, c.name ASC;
