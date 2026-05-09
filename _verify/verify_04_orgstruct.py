"""
Логическая верификация решений БД 4 (orgstruct) на SQLite.
SQLite поддерживает WITH RECURSIVE; STRING_AGG -> GROUP_CONCAT через подзапрос
с явным ORDER BY в источнике (стабильно с SQLite >= 3.30 для FROM-сортировки).
"""
import sqlite3

con = sqlite3.connect(":memory:")
cur = con.cursor()

cur.executescript("""
CREATE TABLE Departments (DepartmentID INT PRIMARY KEY, DepartmentName TEXT NOT NULL);
CREATE TABLE Roles (RoleID INT PRIMARY KEY, RoleName TEXT NOT NULL);
CREATE TABLE Employees (
    EmployeeID INT PRIMARY KEY, Name TEXT NOT NULL, Position TEXT,
    ManagerID INT, DepartmentID INT, RoleID INT,
    FOREIGN KEY (ManagerID) REFERENCES Employees(EmployeeID),
    FOREIGN KEY (DepartmentID) REFERENCES Departments(DepartmentID),
    FOREIGN KEY (RoleID) REFERENCES Roles(RoleID)
);
CREATE TABLE Projects (
    ProjectID INT PRIMARY KEY, ProjectName TEXT NOT NULL,
    StartDate TEXT, EndDate TEXT, DepartmentID INT,
    FOREIGN KEY (DepartmentID) REFERENCES Departments(DepartmentID)
);
CREATE TABLE Tasks (
    TaskID INT PRIMARY KEY, TaskName TEXT NOT NULL,
    AssignedTo INT, ProjectID INT,
    FOREIGN KEY (AssignedTo) REFERENCES Employees(EmployeeID),
    FOREIGN KEY (ProjectID) REFERENCES Projects(ProjectID)
);

INSERT INTO Departments VALUES
(1,'Отдел продаж'),(2,'Отдел маркетинга'),(3,'IT-отдел'),
(4,'Отдел разработки'),(5,'Отдел поддержки');

INSERT INTO Roles VALUES
(1,'Менеджер'),(2,'Директор'),(3,'Генеральный директор'),
(4,'Разработчик'),(5,'Специалист по поддержке'),(6,'Маркетолог');

INSERT INTO Employees VALUES
(1,'Иван Иванов','Генеральный директор',NULL,1,3),
(2,'Петр Петров','Директор по продажам',1,1,2),
(3,'Светлана Светлова','Директор по маркетингу',1,2,2),
(4,'Алексей Алексеев','Менеджер по продажам',2,1,1),
(5,'Мария Мариева','Менеджер по маркетингу',3,2,1),
(6,'Андрей Андреев','Разработчик',1,4,4),
(7,'Елена Еленова','Специалист по поддержке',1,5,5),
(8,'Олег Олегов','Менеджер по продукту',2,1,1),
(9,'Татьяна Татеева','Маркетолог',3,2,6),
(10,'Николай Николаев','Разработчик',6,4,4),
(11,'Ирина Иринина','Разработчик',6,4,4),
(12,'Сергей Сергеев','Специалист по поддержке',7,5,5),
(13,'Кристина Кристинина','Менеджер по продажам',4,1,1),
(14,'Дмитрий Дмитриев','Маркетолог',3,2,6),
(15,'Виктор Викторов','Менеджер по продажам',4,1,1),
(16,'Анастасия Анастасиева','Специалист по поддержке',7,5,5),
(17,'Максим Максимов','Разработчик',6,4,4),
(18,'Людмила Людмилова','Специалист по маркетингу',3,2,6),
(19,'Наталья Натальева','Менеджер по продажам',4,1,1),
(20,'Александр Александров','Менеджер по маркетингу',3,2,1),
(21,'Галина Галина','Специалист по поддержке',7,5,5),
(22,'Павел Павлов','Разработчик',6,4,4),
(23,'Марина Маринина','Специалист по маркетингу',3,2,6),
(24,'Станислав Станиславов','Менеджер по продажам',4,1,1),
(25,'Екатерина Екатеринина','Специалист по поддержке',7,5,5),
(26,'Денис Денисов','Разработчик',6,4,4),
(27,'Ольга Ольгина','Маркетолог',3,2,6),
(28,'Игорь Игорев','Менеджер по продукту',2,1,1),
(29,'Анастасия Анастасиевна','Специалист по поддержке',7,5,5),
(30,'Валентин Валентинов','Разработчик',6,4,4);

INSERT INTO Projects VALUES
(1,'Проект A','2025-01-01','2025-12-31',1),
(2,'Проект B','2025-02-01','2025-11-30',2),
(3,'Проект C','2025-03-01','2025-10-31',4),
(4,'Проект D','2025-04-01','2025-09-30',5),
(5,'Проект E','2025-05-01','2025-08-31',3);

INSERT INTO Tasks VALUES
(1,'Задача 1: Подготовка отчета по продажам',4,1),
(2,'Задача 2: Анализ рынка',9,2),
(3,'Задача 3: Разработка нового функционала',10,3),
(4,'Задача 4: Поддержка клиентов',12,4),
(5,'Задача 5: Создание рекламной кампании',5,2),
(6,'Задача 6: Обновление документации',6,3),
(7,'Задача 7: Проведение тренинга для сотрудников',8,1),
(8,'Задача 8: Тестирование нового продукта',11,3),
(9,'Задача 9: Ответы на запросы клиентов',12,4),
(10,'Задача 10: Подготовка маркетинговых материалов',9,2),
(11,'Задача 11: Интеграция с новым API',10,3),
(12,'Задача 12: Настройка системы поддержки',7,5),
(13,'Задача 13: Проведение анализа конкурентов',9,2),
(14,'Задача 14: Создание презентации для клиентов',4,1),
(15,'Задача 15: Обновление сайта',6,3);
""")

ok = True
def run(label, sql, expected):
    global ok
    print(f"\n=== {label} ===")
    rows = cur.execute(sql).fetchall()
    if rows == expected:
        print(f"MATCH ({len(rows)} rows)")
    else:
        ok = False
        print(f"MISMATCH: actual {len(rows)} rows, expected {len(expected)}")
        for i,(a,e) in enumerate(zip(rows, expected)):
            if a != e:
                print(f"  row {i}: ACTUAL  {a}")
                print(f"        EXPECTED {e}")
        if len(rows) > len(expected):
            for r in rows[len(expected):]: print(f"  extra: {r}")
        if len(expected) > len(rows):
            for r in expected[len(rows):]: print(f"  missing: {r}")

# ---------- Task 1 ----------
sql_t1 = """
WITH RECURSIVE subs AS (
    SELECT EmployeeID, Name, ManagerID, DepartmentID, RoleID
    FROM Employees WHERE EmployeeID = 1
    UNION ALL
    SELECT e.EmployeeID, e.Name, e.ManagerID, e.DepartmentID, e.RoleID
    FROM Employees e JOIN subs s ON e.ManagerID = s.EmployeeID
),
dept_projects AS (
    SELECT DepartmentID,
           (SELECT GROUP_CONCAT(pn, ', ') FROM
              (SELECT ProjectName AS pn FROM Projects p2
               WHERE p2.DepartmentID=p.DepartmentID ORDER BY ProjectName)) AS ProjectNames
    FROM Projects p GROUP BY DepartmentID
),
emp_tasks AS (
    SELECT AssignedTo AS EmployeeID,
           (SELECT GROUP_CONCAT(tn, ', ') FROM
              (SELECT TaskName AS tn FROM Tasks t2
               WHERE t2.AssignedTo=t.AssignedTo ORDER BY TaskName)) AS TaskNames
    FROM Tasks t WHERE AssignedTo IS NOT NULL
    GROUP BY AssignedTo
)
SELECT s.EmployeeID, s.Name AS EmployeeName, s.ManagerID,
       d.DepartmentName, r.RoleName, dp.ProjectNames, et.TaskNames
FROM subs s
LEFT JOIN Departments d ON d.DepartmentID = s.DepartmentID
LEFT JOIN Roles r ON r.RoleID = s.RoleID
LEFT JOIN dept_projects dp ON dp.DepartmentID = s.DepartmentID
LEFT JOIN emp_tasks et ON et.EmployeeID = s.EmployeeID
ORDER BY s.Name ASC;
"""
exp_t1 = [
    (20,'Александр Александров',3,'Отдел маркетинга','Менеджер','Проект B',None),
    (4,'Алексей Алексеев',2,'Отдел продаж','Менеджер','Проект A',
        'Задача 14: Создание презентации для клиентов, Задача 1: Подготовка отчета по продажам'),
    (16,'Анастасия Анастасиева',7,'Отдел поддержки','Специалист по поддержке','Проект D',None),
    (29,'Анастасия Анастасиевна',7,'Отдел поддержки','Специалист по поддержке','Проект D',None),
    (6,'Андрей Андреев',1,'Отдел разработки','Разработчик','Проект C',
        'Задача 15: Обновление сайта, Задача 6: Обновление документации'),
    (30,'Валентин Валентинов',6,'Отдел разработки','Разработчик','Проект C',None),
    (15,'Виктор Викторов',4,'Отдел продаж','Менеджер','Проект A',None),
    (21,'Галина Галина',7,'Отдел поддержки','Специалист по поддержке','Проект D',None),
    (26,'Денис Денисов',6,'Отдел разработки','Разработчик','Проект C',None),
    (14,'Дмитрий Дмитриев',3,'Отдел маркетинга','Маркетолог','Проект B',None),
    (25,'Екатерина Екатеринина',7,'Отдел поддержки','Специалист по поддержке','Проект D',None),
    (7,'Елена Еленова',1,'Отдел поддержки','Специалист по поддержке','Проект D',
        'Задача 12: Настройка системы поддержки'),
    (1,'Иван Иванов',None,'Отдел продаж','Генеральный директор','Проект A',None),
    (28,'Игорь Игорев',2,'Отдел продаж','Менеджер','Проект A',None),
    (11,'Ирина Иринина',6,'Отдел разработки','Разработчик','Проект C',
        'Задача 8: Тестирование нового продукта'),
    (13,'Кристина Кристинина',4,'Отдел продаж','Менеджер','Проект A',None),
    (18,'Людмила Людмилова',3,'Отдел маркетинга','Маркетолог','Проект B',None),
    (17,'Максим Максимов',6,'Отдел разработки','Разработчик','Проект C',None),
    (23,'Марина Маринина',3,'Отдел маркетинга','Маркетолог','Проект B',None),
    (5,'Мария Мариева',3,'Отдел маркетинга','Менеджер','Проект B',
        'Задача 5: Создание рекламной кампании'),
    (19,'Наталья Натальева',4,'Отдел продаж','Менеджер','Проект A',None),
    (10,'Николай Николаев',6,'Отдел разработки','Разработчик','Проект C',
        'Задача 11: Интеграция с новым API, Задача 3: Разработка нового функционала'),
    (8,'Олег Олегов',2,'Отдел продаж','Менеджер','Проект A',
        'Задача 7: Проведение тренинга для сотрудников'),
    (27,'Ольга Ольгина',3,'Отдел маркетинга','Маркетолог','Проект B',None),
    (22,'Павел Павлов',6,'Отдел разработки','Разработчик','Проект C',None),
    (2,'Петр Петров',1,'Отдел продаж','Директор','Проект A',None),
    (3,'Светлана Светлова',1,'Отдел маркетинга','Директор','Проект B',None),
    (12,'Сергей Сергеев',7,'Отдел поддержки','Специалист по поддержке','Проект D',
        'Задача 4: Поддержка клиентов, Задача 9: Ответы на запросы клиентов'),
    (24,'Станислав Станиславов',4,'Отдел продаж','Менеджер','Проект A',None),
    (9,'Татьяна Татеева',3,'Отдел маркетинга','Маркетолог','Проект B',
        'Задача 10: Подготовка маркетинговых материалов, Задача 13: Проведение анализа конкурентов, Задача 2: Анализ рынка'),
]
run("Task 1", sql_t1, exp_t1)

# ---------- Task 2 ----------
# дополнительно: TotalTasks (число задач), TotalSubordinates (прямые подчинённые).
direct_subs_count = {1:4, 2:3, 3:7, 4:4, 6:6, 7:5}  # из данных; остальное = 0
task_counts = {4:2, 5:1, 6:2, 7:1, 8:1, 9:3, 10:2, 11:1, 12:2}  # из таблицы Tasks

exp_t2 = []
for row in exp_t1:
    eid = row[0]
    exp_t2.append(row + (task_counts.get(eid,0), direct_subs_count.get(eid,0)))

sql_t2 = """
WITH RECURSIVE subs AS (
    SELECT EmployeeID, Name, ManagerID, DepartmentID, RoleID
    FROM Employees WHERE EmployeeID = 1
    UNION ALL
    SELECT e.EmployeeID, e.Name, e.ManagerID, e.DepartmentID, e.RoleID
    FROM Employees e JOIN subs s ON e.ManagerID = s.EmployeeID
),
dept_projects AS (
    SELECT DepartmentID,
           (SELECT GROUP_CONCAT(pn, ', ') FROM
              (SELECT ProjectName AS pn FROM Projects p2
               WHERE p2.DepartmentID=p.DepartmentID ORDER BY ProjectName)) AS ProjectNames
    FROM Projects p GROUP BY DepartmentID
),
emp_tasks AS (
    SELECT AssignedTo AS EmployeeID,
           (SELECT GROUP_CONCAT(tn, ', ') FROM
              (SELECT TaskName AS tn FROM Tasks t2
               WHERE t2.AssignedTo=t.AssignedTo ORDER BY TaskName)) AS TaskNames,
           COUNT(*) AS TotalTasks
    FROM Tasks t WHERE AssignedTo IS NOT NULL
    GROUP BY AssignedTo
),
direct_subs AS (
    SELECT ManagerID, COUNT(*) AS TotalSubordinates
    FROM Employees WHERE ManagerID IS NOT NULL GROUP BY ManagerID
)
SELECT s.EmployeeID, s.Name AS EmployeeName, s.ManagerID,
       d.DepartmentName, r.RoleName, dp.ProjectNames, et.TaskNames,
       COALESCE(et.TotalTasks, 0) AS TotalTasks,
       COALESCE(ds.TotalSubordinates, 0) AS TotalSubordinates
FROM subs s
LEFT JOIN Departments d ON d.DepartmentID = s.DepartmentID
LEFT JOIN Roles r ON r.RoleID = s.RoleID
LEFT JOIN dept_projects dp ON dp.DepartmentID = s.DepartmentID
LEFT JOIN emp_tasks et ON et.EmployeeID = s.EmployeeID
LEFT JOIN direct_subs ds ON ds.ManagerID = s.EmployeeID
ORDER BY s.Name ASC;
"""
run("Task 2", sql_t2, exp_t2)

# ---------- Task 3 ----------
sql_t3 = """
WITH RECURSIVE descendants AS (
    SELECT EmployeeID AS root_id, EmployeeID AS desc_id FROM Employees
    UNION ALL
    SELECT d.root_id, e.EmployeeID
    FROM descendants d JOIN Employees e ON e.ManagerID = d.desc_id
),
sub_count AS (
    SELECT root_id AS EmployeeID, COUNT(*) - 1 AS TotalSubordinates
    FROM descendants GROUP BY root_id
),
dept_projects AS (
    SELECT DepartmentID,
           (SELECT GROUP_CONCAT(pn, ', ') FROM
              (SELECT ProjectName AS pn FROM Projects p2
               WHERE p2.DepartmentID=p.DepartmentID ORDER BY ProjectName)) AS ProjectNames
    FROM Projects p GROUP BY DepartmentID
),
emp_tasks AS (
    SELECT AssignedTo AS EmployeeID,
           (SELECT GROUP_CONCAT(tn, ', ') FROM
              (SELECT TaskName AS tn FROM Tasks t2
               WHERE t2.AssignedTo=t.AssignedTo ORDER BY TaskName)) AS TaskNames
    FROM Tasks t WHERE AssignedTo IS NOT NULL
    GROUP BY AssignedTo
)
SELECT e.EmployeeID, e.Name, e.ManagerID,
       d.DepartmentName, r.RoleName,
       dp.ProjectNames, et.TaskNames,
       sc.TotalSubordinates
FROM Employees e
JOIN Roles r ON r.RoleID = e.RoleID
LEFT JOIN Departments d ON d.DepartmentID = e.DepartmentID
LEFT JOIN dept_projects dp ON dp.DepartmentID = e.DepartmentID
LEFT JOIN emp_tasks et ON et.EmployeeID = e.EmployeeID
JOIN sub_count sc ON sc.EmployeeID = e.EmployeeID
WHERE r.RoleName = 'Менеджер' AND sc.TotalSubordinates > 0
ORDER BY e.Name ASC;
"""
exp_t3 = [
    (4,'Алексей Алексеев',2,'Отдел продаж','Менеджер','Проект A',
     'Задача 14: Создание презентации для клиентов, Задача 1: Подготовка отчета по продажам',4),
]
run("Task 3", sql_t3, exp_t3)

print("\n", "ALL OK" if ok else "FAIL")
