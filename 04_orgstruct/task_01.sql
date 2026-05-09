-- =========================================================
-- БД 4. Задача 1.
-- Рекурсивный обход всех подчинённых Ивана Иванова (id=1),
-- включая его самого. Для каждого: ID, имя, ManagerID, отдел,
-- роль, проекты отдела (через ", "), задачи (через ", ").
-- Сортировка: по имени сотрудника.
-- =========================================================

WITH RECURSIVE subs AS (
    -- база: Иван Иванов
    SELECT EmployeeID, Name, ManagerID, DepartmentID, RoleID
    FROM   Employees
    WHERE  EmployeeID = 1

    UNION ALL

    -- шаг рекурсии: подчинённые подчинённых
    SELECT e.EmployeeID, e.Name, e.ManagerID, e.DepartmentID, e.RoleID
    FROM   Employees e
    JOIN   subs s ON e.ManagerID = s.EmployeeID
),
dept_projects AS (
    SELECT DepartmentID,
           STRING_AGG(ProjectName, ', ' ORDER BY ProjectName) AS ProjectNames
    FROM   Projects
    GROUP  BY DepartmentID
),
emp_tasks AS (
    SELECT AssignedTo                                       AS EmployeeID,
           STRING_AGG(TaskName, ', ' ORDER BY TaskName)     AS TaskNames
    FROM   Tasks
    WHERE  AssignedTo IS NOT NULL
    GROUP  BY AssignedTo
)
SELECT s.EmployeeID,
       s.Name           AS EmployeeName,
       s.ManagerID,
       d.DepartmentName,
       r.RoleName,
       dp.ProjectNames,
       et.TaskNames
FROM   subs          s
LEFT   JOIN Departments  d  ON d.DepartmentID = s.DepartmentID
LEFT   JOIN Roles        r  ON r.RoleID       = s.RoleID
LEFT   JOIN dept_projects dp ON dp.DepartmentID = s.DepartmentID
LEFT   JOIN emp_tasks    et ON et.EmployeeID = s.EmployeeID
ORDER  BY s.Name ASC;
