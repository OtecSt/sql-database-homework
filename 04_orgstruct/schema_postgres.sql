-- =========================================================
-- БД 4. Org Structure. Схема (PostgreSQL 17). Идемпотентный.
-- =========================================================

DROP TABLE IF EXISTS Tasks       CASCADE;
DROP TABLE IF EXISTS Projects    CASCADE;
DROP TABLE IF EXISTS Employees   CASCADE;
DROP TABLE IF EXISTS Roles       CASCADE;
DROP TABLE IF EXISTS Departments CASCADE;

CREATE TABLE Departments (
    DepartmentID   INT          PRIMARY KEY,
    DepartmentName VARCHAR(100) NOT NULL
);

CREATE TABLE Roles (
    RoleID   INT          PRIMARY KEY,
    RoleName VARCHAR(100) NOT NULL
);

CREATE TABLE Employees (
    EmployeeID   INT          PRIMARY KEY,
    Name         VARCHAR(100) NOT NULL,
    Position     VARCHAR(100),
    ManagerID    INT,
    DepartmentID INT,
    RoleID       INT,
    FOREIGN KEY (ManagerID)    REFERENCES Employees(EmployeeID)   ON DELETE SET NULL,
    FOREIGN KEY (DepartmentID) REFERENCES Departments(DepartmentID) ON DELETE CASCADE,
    FOREIGN KEY (RoleID)       REFERENCES Roles(RoleID)            ON DELETE SET NULL
);

CREATE TABLE Projects (
    ProjectID    INT          PRIMARY KEY,
    ProjectName  VARCHAR(100) NOT NULL,
    StartDate    DATE,
    EndDate      DATE,
    DepartmentID INT,
    FOREIGN KEY (DepartmentID) REFERENCES Departments(DepartmentID) ON DELETE CASCADE
);

CREATE TABLE Tasks (
    TaskID     INT          PRIMARY KEY,
    TaskName   VARCHAR(100) NOT NULL,
    AssignedTo INT,
    ProjectID  INT,
    FOREIGN KEY (AssignedTo) REFERENCES Employees(EmployeeID) ON DELETE SET NULL,
    FOREIGN KEY (ProjectID)  REFERENCES Projects(ProjectID)   ON DELETE CASCADE
);
