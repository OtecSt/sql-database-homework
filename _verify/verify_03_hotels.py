"""
Логическая верификация решений БД 3 (hotels) на SQLite.
PG-функции STRING_AGG, BOOL_OR заменены на SQLite-эквиваленты:
GROUP_CONCAT, MAX(CASE...). Разности дат — через julianday.
"""
import sqlite3

con = sqlite3.connect(":memory:")
cur = con.cursor()

cur.executescript("""
CREATE TABLE Hotel (ID_hotel INT PRIMARY KEY, name TEXT NOT NULL, location TEXT NOT NULL);
CREATE TABLE Room (
    ID_room INT PRIMARY KEY, ID_hotel INT,
    room_type TEXT NOT NULL CHECK (room_type IN ('Single','Double','Suite')),
    price NUMERIC NOT NULL, capacity INT NOT NULL,
    FOREIGN KEY (ID_hotel) REFERENCES Hotel(ID_hotel)
);
CREATE TABLE Customer (
    ID_customer INT PRIMARY KEY, name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL, phone TEXT NOT NULL
);
CREATE TABLE Booking (
    ID_booking INT PRIMARY KEY, ID_room INT, ID_customer INT,
    check_in_date TEXT NOT NULL, check_out_date TEXT NOT NULL,
    FOREIGN KEY (ID_room) REFERENCES Room(ID_room),
    FOREIGN KEY (ID_customer) REFERENCES Customer(ID_customer)
);

INSERT INTO Hotel VALUES
(1,'Grand Hotel','Paris, France'),(2,'Ocean View Resort','Miami, USA'),
(3,'Mountain Retreat','Aspen, USA'),(4,'City Center Inn','New York, USA'),
(5,'Desert Oasis','Las Vegas, USA'),(6,'Lakeside Lodge','Lake Tahoe, USA'),
(7,'Historic Castle','Edinburgh, Scotland'),(8,'Tropical Paradise','Bali, Indonesia'),
(9,'Business Suites','Tokyo, Japan'),(10,'Eco-Friendly Hotel','Copenhagen, Denmark');

INSERT INTO Room VALUES
(1,1,'Single',150,1),(2,1,'Double',200,2),(3,1,'Suite',350,4),
(4,2,'Single',120,1),(5,2,'Double',180,2),(6,2,'Suite',300,4),
(7,3,'Double',250,2),(8,3,'Suite',400,4),
(9,4,'Single',100,1),(10,4,'Double',150,2),
(11,5,'Single',90,1),(12,5,'Double',140,2),
(13,6,'Suite',280,4),(14,7,'Double',220,2),
(15,8,'Single',130,1),(16,8,'Double',190,2),
(17,9,'Suite',360,4),(18,10,'Single',110,1),(19,10,'Double',160,2);

INSERT INTO Customer VALUES
(1,'John Doe','john.doe@example.com','+1234567890'),
(2,'Jane Smith','jane.smith@example.com','+0987654321'),
(3,'Alice Johnson','alice.johnson@example.com','+1122334455'),
(4,'Bob Brown','bob.brown@example.com','+2233445566'),
(5,'Charlie White','charlie.white@example.com','+3344556677'),
(6,'Diana Prince','diana.prince@example.com','+4455667788'),
(7,'Ethan Hunt','ethan.hunt@example.com','+5566778899'),
(8,'Fiona Apple','fiona.apple@example.com','+6677889900'),
(9,'George Washington','george.washington@example.com','+7788990011'),
(10,'Hannah Montana','hannah.montana@example.com','+8899001122');

INSERT INTO Booking VALUES
(1,1,1,'2025-05-01','2025-05-05'),(2,2,2,'2025-05-02','2025-05-06'),
(3,3,3,'2025-05-03','2025-05-07'),(4,4,4,'2025-05-04','2025-05-08'),
(5,5,5,'2025-05-05','2025-05-09'),(6,6,6,'2025-05-06','2025-05-10'),
(7,7,7,'2025-05-07','2025-05-11'),(8,8,8,'2025-05-08','2025-05-12'),
(9,9,9,'2025-05-09','2025-05-13'),(10,10,10,'2025-05-10','2025-05-14'),
(11,1,2,'2025-05-11','2025-05-15'),(12,2,3,'2025-05-12','2025-05-14'),
(13,3,4,'2025-05-13','2025-05-15'),(14,4,5,'2025-05-14','2025-05-16'),
(15,5,6,'2025-05-15','2025-05-16'),(16,6,7,'2025-05-16','2025-05-18'),
(17,7,8,'2025-05-17','2025-05-21'),(18,8,9,'2025-05-18','2025-05-19'),
(19,9,10,'2025-05-19','2025-05-22'),(20,10,1,'2025-05-20','2025-05-22'),
(21,1,2,'2025-05-21','2025-05-23'),(22,2,3,'2025-05-22','2025-05-25'),
(23,3,4,'2025-05-23','2025-05-26'),(24,4,5,'2025-05-24','2025-05-25'),
(25,5,6,'2025-05-25','2025-05-27'),(26,6,7,'2025-05-26','2025-05-29');
""")

ok = True
def run(label, sql, expected):
    global ok
    print(f"\n=== {label} ===")
    rows = [tuple(round(x,4) if isinstance(x,float) else x for x in r)
            for r in cur.execute(sql).fetchall()]
    for r in rows: print(r)
    if rows == expected:
        print("MATCH")
    else:
        ok = False
        print(f"MISMATCH expected:\n  {expected}")

# Task 1.
# В SQLite GROUP_CONCAT не гарантирует ORDER BY до 3.44, но 3.37 здесь —
# воспользуемся подзапросом для упорядочивания внутри агрегата.
run("Task 1", """
SELECT c.name, c.email, c.phone,
       COUNT(*) AS total_bookings,
       (SELECT GROUP_CONCAT(hn, ', ')
        FROM (SELECT DISTINCT h2.name AS hn
              FROM Booking b2 JOIN Room r2 ON r2.ID_room=b2.ID_room
              JOIN Hotel h2 ON h2.ID_hotel=r2.ID_hotel
              WHERE b2.ID_customer = c.ID_customer
              ORDER BY h2.name)) AS hotels,
       ROUND(AVG(julianday(b.check_out_date)-julianday(b.check_in_date)), 4) AS avg_stay_days
FROM Booking b
JOIN Customer c ON c.ID_customer=b.ID_customer
JOIN Room r ON r.ID_room=b.ID_room
JOIN Hotel h ON h.ID_hotel=r.ID_hotel
GROUP BY c.ID_customer, c.name, c.email, c.phone
HAVING COUNT(*) > 2 AND COUNT(DISTINCT h.ID_hotel) > 1
ORDER BY total_bookings DESC, c.name ASC;
""", [
    ('Bob Brown','bob.brown@example.com','+2233445566',3,'Grand Hotel, Ocean View Resort',3.0),
    ('Ethan Hunt','ethan.hunt@example.com','+5566778899',3,'Mountain Retreat, Ocean View Resort',3.0),
])

# Task 2.
run("Task 2", """
WITH per_customer AS (
    SELECT b.ID_customer, cu.name,
           COUNT(*) AS total_bookings,
           COUNT(DISTINCT r.ID_hotel) AS unique_hotels,
           SUM(r.price) AS total_spent
    FROM Booking b
    JOIN Customer cu ON cu.ID_customer=b.ID_customer
    JOIN Room r ON r.ID_room=b.ID_room
    GROUP BY b.ID_customer, cu.name
),
q1 AS (SELECT ID_customer,name,total_bookings,unique_hotels,total_spent FROM per_customer
       WHERE total_bookings > 2 AND unique_hotels > 1),
q2 AS (SELECT ID_customer,name,total_spent,total_bookings FROM per_customer
       WHERE total_spent > 500)
SELECT q1.ID_customer, q1.name, q1.total_bookings, q1.total_spent, q1.unique_hotels
FROM q1 JOIN q2 ON q2.ID_customer=q1.ID_customer
ORDER BY q1.total_spent ASC;
""", [
    (4,'Bob Brown',3,820.0,2),
    (7,'Ethan Hunt',3,850.0,2),
])

# Task 3.
run("Task 3", """
WITH hotel_cat AS (
    SELECT h.ID_hotel, h.name AS hotel_name,
           CASE
             WHEN AVG(r.price) <  175 THEN 'Дешевый'
             WHEN AVG(r.price) <= 300 THEN 'Средний'
             ELSE 'Дорогой'
           END AS category
    FROM Hotel h JOIN Room r ON r.ID_hotel=h.ID_hotel
    GROUP BY h.ID_hotel, h.name
),
visits AS (
    SELECT DISTINCT b.ID_customer, cu.name AS customer_name,
                    hc.hotel_name, hc.category
    FROM Booking b
    JOIN Customer cu ON cu.ID_customer=b.ID_customer
    JOIN Room r ON r.ID_room=b.ID_room
    JOIN hotel_cat hc ON hc.ID_hotel=r.ID_hotel
)
SELECT v.ID_customer, v.customer_name AS name,
       CASE
         WHEN MAX(category='Дорогой')=1 THEN 'Дорогой'
         WHEN MAX(category='Средний')=1 THEN 'Средний'
         ELSE 'Дешевый'
       END AS preferred_hotel_type,
       (SELECT GROUP_CONCAT(hn, ',') FROM
         (SELECT DISTINCT hotel_name AS hn FROM visits v2
          WHERE v2.ID_customer=v.ID_customer ORDER BY hotel_name)) AS visited_hotels
FROM visits v
GROUP BY v.ID_customer, v.customer_name
ORDER BY CASE
           WHEN MAX(category='Дорогой')=1 THEN 3
           WHEN MAX(category='Средний')=1 THEN 2
           ELSE 1
         END, v.ID_customer ASC;
""", [
    (10,'Hannah Montana','Дешевый','City Center Inn'),
    (1,'John Doe','Средний','City Center Inn,Grand Hotel'),
    (2,'Jane Smith','Средний','Grand Hotel'),
    (3,'Alice Johnson','Средний','Grand Hotel'),
    (4,'Bob Brown','Средний','Grand Hotel,Ocean View Resort'),
    (5,'Charlie White','Средний','Ocean View Resort'),
    (6,'Diana Prince','Средний','Ocean View Resort'),
    (7,'Ethan Hunt','Дорогой','Mountain Retreat,Ocean View Resort'),
    (8,'Fiona Apple','Дорогой','Mountain Retreat'),
    (9,'George Washington','Дорогой','City Center Inn,Mountain Retreat'),
])

print("\n", "ALL OK" if ok else "FAIL")
