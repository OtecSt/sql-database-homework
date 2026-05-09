"""
Логическая верификация решений БД 2 (races) на SQLite.
Решения в репозитории — PostgreSQL; здесь только адаптируем CAST к ROUND
(в SQLite NUMERIC(10,4) не приводит к фиксированной точности при выводе).
"""
import sqlite3, textwrap

con = sqlite3.connect(":memory:")
cur = con.cursor()

cur.executescript("""
CREATE TABLE Classes (
    class TEXT PRIMARY KEY, type TEXT NOT NULL, country TEXT NOT NULL,
    numDoors INT NOT NULL, engineSize NUMERIC NOT NULL, weight INT NOT NULL
);
CREATE TABLE Cars (
    name TEXT PRIMARY KEY, class TEXT NOT NULL, year INT NOT NULL,
    FOREIGN KEY (class) REFERENCES Classes(class)
);
CREATE TABLE Races (name TEXT PRIMARY KEY, date TEXT NOT NULL);
CREATE TABLE Results (
    car TEXT NOT NULL, race TEXT NOT NULL, position INT NOT NULL,
    PRIMARY KEY (car, race),
    FOREIGN KEY (car) REFERENCES Cars(name),
    FOREIGN KEY (race) REFERENCES Races(name)
);

INSERT INTO Classes VALUES
('SportsCar','Racing','USA',2,3.5,1500),
('Sedan','Street','Germany',4,2.0,1200),
('SUV','Street','Japan',4,2.5,1800),
('Hatchback','Street','France',5,1.6,1100),
('Convertible','Racing','Italy',2,3.0,1300),
('Coupe','Street','USA',2,2.5,1400),
('Luxury Sedan','Street','Germany',4,3.0,1600),
('Pickup','Street','USA',2,2.8,2000);

INSERT INTO Cars VALUES
('Ford Mustang','SportsCar',2020),('BMW 3 Series','Sedan',2019),
('Toyota RAV4','SUV',2021),('Renault Clio','Hatchback',2020),
('Ferrari 488','Convertible',2019),('Chevrolet Camaro','Coupe',2021),
('Mercedes-Benz S-Class','Luxury Sedan',2022),('Ford F-150','Pickup',2021),
('Audi A4','Sedan',2018),('Nissan Rogue','SUV',2020);

INSERT INTO Races VALUES
('Indy 500','2023-05-28'),('Le Mans','2023-06-10'),
('Monaco Grand Prix','2023-05-28'),('Daytona 500','2023-02-19'),
('Spa 24 Hours','2023-07-29'),('Bathurst 1000','2023-10-08'),
('Nürburgring 24 Hours','2023-06-17'),
('Pikes Peak International Hill Climb','2023-06-25');

INSERT INTO Results VALUES
('Ford Mustang','Indy 500',1),('BMW 3 Series','Le Mans',3),
('Toyota RAV4','Monaco Grand Prix',2),('Renault Clio','Daytona 500',5),
('Ferrari 488','Le Mans',1),('Chevrolet Camaro','Monaco Grand Prix',4),
('Mercedes-Benz S-Class','Spa 24 Hours',2),('Ford F-150','Bathurst 1000',6),
('Audi A4','Nürburgring 24 Hours',8),
('Nissan Rogue','Pikes Peak International Hill Climb',3);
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
        print(f"MISMATCH\n  expected: {expected}")

# Task 1.
run("Task 1", """
WITH car_stats AS (
    SELECT c.name AS car_name, c.class AS car_class, c.year AS car_year,
           ROUND(AVG(r.position), 4) AS average_position,
           COUNT(*) AS race_count
    FROM Cars c JOIN Results r ON r.car = c.name
    GROUP BY c.name, c.class, c.year
), ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY car_class
                                 ORDER BY average_position, car_name) AS rn
    FROM car_stats
)
SELECT car_name, car_class, average_position, race_count
FROM ranked WHERE rn = 1
ORDER BY average_position ASC, car_year ASC, car_name ASC;
""", [
    ('Ferrari 488','Convertible',1.0,1),
    ('Ford Mustang','SportsCar',1.0,1),
    ('Toyota RAV4','SUV',2.0,1),
    ('Mercedes-Benz S-Class','Luxury Sedan',2.0,1),
    ('BMW 3 Series','Sedan',3.0,1),
    ('Chevrolet Camaro','Coupe',4.0,1),
    ('Renault Clio','Hatchback',5.0,1),
    ('Ford F-150','Pickup',6.0,1),
])

# Task 2.
run("Task 2", """
SELECT c.name, c.class, ROUND(AVG(r.position),4), COUNT(*), cls.country
FROM Cars c JOIN Results r ON r.car=c.name
JOIN Classes cls ON cls.class=c.class
GROUP BY c.name, c.class, cls.country
ORDER BY 3 ASC, 1 ASC LIMIT 1;
""", [('Ferrari 488','Convertible',1.0,1,'Italy')])

# Task 3.
run("Task 3", """
WITH class_avg AS (
    SELECT c.class AS car_class, AVG(r.position) AS class_avg_pos,
           COUNT(*) AS total_races
    FROM Cars c JOIN Results r ON r.car=c.name
    GROUP BY c.class
), target AS (
    SELECT car_class, total_races
    FROM class_avg
    WHERE class_avg_pos = (SELECT MIN(class_avg_pos) FROM class_avg)
)
SELECT c.name, c.class, ROUND(AVG(r.position),4), COUNT(*),
       cls.country, t.total_races
FROM Cars c JOIN Results r ON r.car=c.name
JOIN Classes cls ON cls.class=c.class
JOIN target t ON t.car_class=c.class
GROUP BY c.name, c.class, cls.country, t.total_races
ORDER BY 3, 1;
""", [
    ('Ferrari 488','Convertible',1.0,1,'Italy',1),
    ('Ford Mustang','SportsCar',1.0,1,'USA',1),
])

# Task 4.
run("Task 4", """
WITH car_avg AS (
    SELECT c.name AS car_name, c.class AS car_class,
           ROUND(AVG(r.position),4) AS average_position,
           COUNT(*) AS race_count
    FROM Cars c JOIN Results r ON r.car=c.name
    GROUP BY c.name, c.class
), class_stats AS (
    SELECT car_class, AVG(average_position) AS class_avg_avg, COUNT(*) AS car_count
    FROM car_avg GROUP BY car_class
)
SELECT ca.car_name, ca.car_class, ca.average_position, ca.race_count, cls.country
FROM car_avg ca
JOIN class_stats cs ON cs.car_class=ca.car_class
JOIN Classes cls ON cls.class=ca.car_class
WHERE cs.car_count >= 2 AND ca.average_position < cs.class_avg_avg
ORDER BY LOWER(ca.car_class), ca.average_position;
""", [
    ('BMW 3 Series','Sedan',3.0,1,'Germany'),
    ('Toyota RAV4','SUV',2.0,1,'Japan'),
])

# Task 5.
run("Task 5", """
WITH car_avg AS (
    SELECT c.name AS car_name, c.class AS car_class,
           ROUND(AVG(r.position),4) AS average_position,
           COUNT(*) AS race_count
    FROM Cars c JOIN Results r ON r.car=c.name
    GROUP BY c.name, c.class
), class_stats AS (
    SELECT car_class, COUNT(*) AS car_count, SUM(race_count) AS total_races
    FROM car_avg GROUP BY car_class
)
SELECT ca.car_name, ca.car_class, ca.average_position, ca.race_count,
       cls.country, cs.total_races, cs.car_count AS low_position_count
FROM car_avg ca
JOIN class_stats cs ON cs.car_class=ca.car_class
JOIN Classes cls ON cls.class=ca.car_class
WHERE ca.average_position > 3.0
ORDER BY low_position_count DESC, ca.car_name;
""", [
    ('Audi A4','Sedan',8.0,1,'Germany',2,2),
    ('Chevrolet Camaro','Coupe',4.0,1,'USA',1,1),
    ('Ford F-150','Pickup',6.0,1,'USA',1,1),
    ('Renault Clio','Hatchback',5.0,1,'France',1,1),
])

print("\n", "ALL OK" if ok else "FAIL")
