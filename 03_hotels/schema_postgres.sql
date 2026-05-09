-- =========================================================
-- БД 3. Hotels. Схема (PostgreSQL 17). Идемпотентный скрипт.
-- =========================================================

DROP TABLE IF EXISTS Booking  CASCADE;
DROP TABLE IF EXISTS Customer CASCADE;
DROP TABLE IF EXISTS Room     CASCADE;
DROP TABLE IF EXISTS Hotel    CASCADE;

CREATE TABLE Hotel (
    ID_hotel INT          PRIMARY KEY,
    name     VARCHAR(255) NOT NULL,
    location VARCHAR(255) NOT NULL
);

CREATE TABLE Room (
    ID_room   INT            PRIMARY KEY,
    ID_hotel  INT,
    room_type VARCHAR(20)    NOT NULL CHECK (room_type IN ('Single', 'Double', 'Suite')),
    price     DECIMAL(10, 2) NOT NULL,
    capacity  INT            NOT NULL,
    FOREIGN KEY (ID_hotel) REFERENCES Hotel(ID_hotel)
);

CREATE TABLE Customer (
    ID_customer INT          PRIMARY KEY,
    name        VARCHAR(255) NOT NULL,
    email       VARCHAR(255) UNIQUE NOT NULL,
    phone       VARCHAR(20)  NOT NULL
);

CREATE TABLE Booking (
    ID_booking     INT  PRIMARY KEY,
    ID_room        INT,
    ID_customer    INT,
    check_in_date  DATE NOT NULL,
    check_out_date DATE NOT NULL,
    FOREIGN KEY (ID_room)     REFERENCES Room(ID_room),
    FOREIGN KEY (ID_customer) REFERENCES Customer(ID_customer)
);
