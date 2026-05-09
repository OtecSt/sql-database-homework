"""
Логическая верификация решений БД 1 (vehicles) на SQLite.
Цель — проверить корректность результатов запросов; финальные .sql написаны
в синтаксисе PostgreSQL, здесь делаем минимальную адаптацию (типы DECIMAL/VARCHAR
SQLite принимает, ENUM не используется).
"""
import sqlite3, textwrap

con = sqlite3.connect(":memory:")
cur = con.cursor()

# Схема (PG-совместимая, SQLite принимает её as-is).
cur.executescript("""
CREATE TABLE Vehicle (
    maker TEXT NOT NULL,
    model TEXT NOT NULL,
    type  TEXT NOT NULL CHECK (type IN ('Car','Motorcycle','Bicycle')),
    PRIMARY KEY (model)
);
CREATE TABLE Car (
    vin TEXT NOT NULL, model TEXT NOT NULL,
    engine_capacity NUMERIC NOT NULL, horsepower INT NOT NULL,
    price NUMERIC NOT NULL,
    transmission TEXT NOT NULL CHECK (transmission IN ('Automatic','Manual')),
    PRIMARY KEY (vin), FOREIGN KEY (model) REFERENCES Vehicle(model)
);
CREATE TABLE Motorcycle (
    vin TEXT NOT NULL, model TEXT NOT NULL,
    engine_capacity NUMERIC NOT NULL, horsepower INT NOT NULL,
    price NUMERIC NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('Sport','Cruiser','Touring')),
    PRIMARY KEY (vin), FOREIGN KEY (model) REFERENCES Vehicle(model)
);
CREATE TABLE Bicycle (
    serial_number TEXT NOT NULL, model TEXT NOT NULL,
    gear_count INT NOT NULL, price NUMERIC NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('Mountain','Road','Hybrid')),
    PRIMARY KEY (serial_number), FOREIGN KEY (model) REFERENCES Vehicle(model)
);
""")

cur.executescript("""
INSERT INTO Vehicle VALUES
('Toyota','Camry','Car'),('Honda','Civic','Car'),('Ford','Mustang','Car'),
('Yamaha','YZF-R1','Motorcycle'),('Harley-Davidson','Sportster','Motorcycle'),('Kawasaki','Ninja','Motorcycle'),
('Trek','Domane','Bicycle'),('Giant','Defy','Bicycle'),('Specialized','Stumpjumper','Bicycle');

INSERT INTO Car VALUES
('1HGCM82633A123456','Camry',2.5,203,24000.00,'Automatic'),
('2HGFG3B53GH123456','Civic',2.0,158,22000.00,'Manual'),
('1FA6P8CF0J1234567','Mustang',5.0,450,55000.00,'Automatic');

INSERT INTO Motorcycle VALUES
('JYARN28E9FA123456','YZF-R1',1.0,200,17000.00,'Sport'),
('1HD1ZK3158K123456','Sportster',1.2,70,12000.00,'Cruiser'),
('JKBVNAF156A123456','Ninja',0.9,150,14000.00,'Sport');

INSERT INTO Bicycle VALUES
('SN123456789','Domane',22,3500.00,'Road'),
('SN987654321','Defy',20,3000.00,'Road'),
('SN456789123','Stumpjumper',30,4000.00,'Mountain');
""")

def run(label, sql, expected):
    print(f"\n=== {label} ===")
    rows = cur.execute(sql).fetchall()
    for r in rows: print(r)
    print("MATCH" if rows == expected else f"MISMATCH\n  expected: {expected}")

# Задача 1.
run("Task 1", """
SELECT v.maker, v.model
FROM Motorcycle m JOIN Vehicle v ON v.model = m.model
WHERE m.horsepower > 150 AND m.price < 20000 AND m.type = 'Sport'
ORDER BY m.horsepower DESC;
""", [('Yamaha','YZF-R1')])

# Задача 2. SQLite не понимает NULLS LAST -- эмулируем через подзапрос + CASE.
run("Task 2", """
SELECT * FROM (
SELECT v.maker, v.model, c.horsepower AS hp, c.engine_capacity AS ec, 'Car' AS vehicle_type
FROM Car c JOIN Vehicle v ON v.model = c.model
WHERE c.horsepower > 150 AND c.engine_capacity < 3 AND c.price < 35000
UNION ALL
SELECT v.maker, v.model, m.horsepower, m.engine_capacity, 'Motorcycle'
FROM Motorcycle m JOIN Vehicle v ON v.model = m.model
WHERE m.horsepower > 150 AND m.engine_capacity < 1.5 AND m.price < 20000
UNION ALL
SELECT v.maker, v.model, NULL, NULL, 'Bicycle'
FROM Bicycle b JOIN Vehicle v ON v.model = b.model
WHERE b.gear_count > 18 AND b.price < 4000
) t
ORDER BY (CASE WHEN hp IS NULL THEN 1 ELSE 0 END), hp DESC;
""", [
    ('Toyota','Camry',203,2.5,'Car'),
    ('Yamaha','YZF-R1',200,1.0,'Motorcycle'),
    ('Honda','Civic',158,2.0,'Car'),
    ('Trek','Domane',None,None,'Bicycle'),
    ('Giant','Defy',None,None,'Bicycle'),
])
