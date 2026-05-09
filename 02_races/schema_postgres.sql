-- =========================================================
-- БД 2. Races. Схема (PostgreSQL 17). Идемпотентный скрипт.
-- =========================================================

DROP TABLE IF EXISTS Results CASCADE;
DROP TABLE IF EXISTS Races   CASCADE;
DROP TABLE IF EXISTS Cars    CASCADE;
DROP TABLE IF EXISTS Classes CASCADE;

-- Класс автомобиля.
CREATE TABLE Classes (
    class      VARCHAR(100)  NOT NULL,
    type       VARCHAR(20)   NOT NULL CHECK (type IN ('Racing', 'Street')),
    country    VARCHAR(100)  NOT NULL,
    numDoors   INT           NOT NULL,
    engineSize DECIMAL(3, 1) NOT NULL,                -- объём двигателя, л
    weight     INT           NOT NULL,                -- масса, кг
    PRIMARY KEY (class)
);

-- Автомобиль.
CREATE TABLE Cars (
    name  VARCHAR(100) NOT NULL,
    class VARCHAR(100) NOT NULL,
    year  INT          NOT NULL,
    PRIMARY KEY (name),
    FOREIGN KEY (class) REFERENCES Classes(class)
);

-- Гонка.
CREATE TABLE Races (
    name VARCHAR(100) NOT NULL,
    date DATE         NOT NULL,
    PRIMARY KEY (name)
);

-- Результат гонки.
CREATE TABLE Results (
    car      VARCHAR(100) NOT NULL,
    race     VARCHAR(100) NOT NULL,
    position INT          NOT NULL,
    PRIMARY KEY (car, race),
    FOREIGN KEY (car)  REFERENCES Cars(name),
    FOREIGN KEY (race) REFERENCES Races(name)
);
