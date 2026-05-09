-- =========================================================
-- БД 3. Задача 3.
-- Категоризация отелей по средней цене номера:
--   Дешевый  : avg < 175
--   Средний  : 175 <= avg <= 300
--   Дорогой  : avg > 300
-- Для каждого клиента предпочитаемый тип = максимальная категория
-- среди посещённых отелей (Дорогой > Средний > Дешевый).
-- Сортировка: Дешевый -> Средний -> Дорогой; внутри — по ID_customer.
-- =========================================================

WITH hotel_cat AS (
    SELECT  h.ID_hotel,
            h.name AS hotel_name,
            CASE
                WHEN AVG(r.price) <  175 THEN 'Дешевый'
                WHEN AVG(r.price) <= 300 THEN 'Средний'
                ELSE                          'Дорогой'
            END AS category
    FROM    Hotel h
    JOIN    Room  r ON r.ID_hotel = h.ID_hotel
    GROUP   BY h.ID_hotel, h.name
),
customer_visits AS (
    SELECT DISTINCT
            b.ID_customer,
            cu.name        AS customer_name,
            hc.hotel_name,
            hc.category
    FROM    Booking  b
    JOIN    Customer cu ON cu.ID_customer = b.ID_customer
    JOIN    Room     r  ON r.ID_room      = b.ID_room
    JOIN    hotel_cat hc ON hc.ID_hotel    = r.ID_hotel
)
SELECT  cv.ID_customer,
        cv.customer_name                                     AS name,
        CASE
            WHEN BOOL_OR(category = 'Дорогой') THEN 'Дорогой'
            WHEN BOOL_OR(category = 'Средний') THEN 'Средний'
            ELSE                                    'Дешевый'
        END                                                  AS preferred_hotel_type,
        STRING_AGG(DISTINCT hotel_name, ',' ORDER BY hotel_name)
                                                             AS visited_hotels
FROM    customer_visits cv
GROUP   BY cv.ID_customer, cv.customer_name
ORDER   BY CASE
              WHEN BOOL_OR(category = 'Дорогой') THEN 3
              WHEN BOOL_OR(category = 'Средний') THEN 2
              ELSE                                    1
           END,
           cv.ID_customer ASC;
