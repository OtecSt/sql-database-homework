-- =========================================================
-- БД 1. Vehicles. Схема (PostgreSQL 17).
-- Идемпотентный скрипт: можно прогонять повторно.
-- =========================================================

DROP TABLE IF EXISTS Bicycle    CASCADE;
DROP TABLE IF EXISTS Motorcycle CASCADE;
DROP TABLE IF EXISTS Car        CASCADE;
DROP TABLE IF EXISTS Vehicle    CASCADE;

-- Базовая таблица: производитель и модель транспортного средства.
CREATE TABLE Vehicle (
    maker VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    type  VARCHAR(20)  NOT NULL CHECK (type IN ('Car', 'Motorcycle', 'Bicycle')),
    PRIMARY KEY (model)
);

-- Автомобили.
CREATE TABLE Car (
    vin             VARCHAR(17)    NOT NULL,
    model           VARCHAR(100)   NOT NULL,
    engine_capacity DECIMAL(4, 2)  NOT NULL,                                          -- объём двигателя, л
    horsepower      INT            NOT NULL,                                          -- мощность, л.с.
    price           DECIMAL(10, 2) NOT NULL,                                          -- цена, USD
    transmission    VARCHAR(20)    NOT NULL CHECK (transmission IN ('Automatic', 'Manual')),
    PRIMARY KEY (vin),
    FOREIGN KEY (model) REFERENCES Vehicle(model)
);

-- Мотоциклы.
CREATE TABLE Motorcycle (
    vin             VARCHAR(17)    NOT NULL,
    model           VARCHAR(100)   NOT NULL,
    engine_capacity DECIMAL(4, 2)  NOT NULL,
    horsepower      INT            NOT NULL,
    price           DECIMAL(10, 2) NOT NULL,
    type            VARCHAR(20)    NOT NULL CHECK (type IN ('Sport', 'Cruiser', 'Touring')),
    PRIMARY KEY (vin),
    FOREIGN KEY (model) REFERENCES Vehicle(model)
);

-- Велосипеды.
CREATE TABLE Bicycle (
    serial_number VARCHAR(20)    NOT NULL,
    model         VARCHAR(100)   NOT NULL,
    gear_count    INT            NOT NULL,
    price         DECIMAL(10, 2) NOT NULL,
    type          VARCHAR(20)    NOT NULL CHECK (type IN ('Mountain', 'Road', 'Hybrid')),
    PRIMARY KEY (serial_number),
    FOREIGN KEY (model) REFERENCES Vehicle(model)
);
