-- =========================================================
-- БД 4. Задача 3.
-- Сотрудники с ролью "Менеджер" и числом РЕКУРСИВНЫХ
-- подчинённых > 0.
-- TotalSubordinates — все потомки в иерархии (не только прямые).
-- =========================================================

WITH RECURSIVE descendants AS (
    -- база: каждый сотрудник — корень своей цепочки
    SELECT EmployeeID AS root_id, EmployeeID AS desc_id
    FROM   Employees

    UNION ALL

    -- шаг: подчинённые текущего потомка
    SELECT d.root_id, e.EmployeeID
    FROM   descendants d
    JOIN   Employees   e ON e.ManagerID = d.desc_id
),
sub_count AS (
    SELECT root_id      AS EmployeeID,
           COUNT(*) - 1 AS TotalSubordinates    -- минус сам сотрудник
    FROM   descendants
    GROUP  BY root_id
),
dept_projects AS (
    SELECT DepartmentID,
           STRING_AGG(ProjectName, ', ' ORDER BY ProjectName) AS ProjectNames
    FROM   Projects
    GROUP  BY DepartmentID
),
emp_tasks AS (
    SELECT AssignedTo                                   AS EmployeeID,
           STRING_AGG(TaskName, ', ' ORDER BY TaskName) AS TaskNames
    FROM   Tasks
    WHERE  AssignedTo IS NOT NULL
    GROUP  BY AssignedTo
)
SELECT e.EmployeeID,
       e.Name              AS EmployeeName,
       e.ManagerID,
       d.DepartmentName,
       r.RoleName,
       dp.ProjectNames,
       et.TaskNames,
       sc.TotalSubordinates
FROM   Employees       e
JOIN   Roles           r  ON r.RoleID       = e.RoleID
LEFT   JOIN Departments d  ON d.DepartmentID = e.DepartmentID
LEFT   JOIN dept_projects dp ON dp.DepartmentID = e.DepartmentID
LEFT   JOIN emp_tasks    et ON et.EmployeeID = e.EmployeeID
JOIN   sub_count       sc ON sc.EmployeeID  = e.EmployeeID
WHERE  r.RoleName            = 'Менеджер'
  AND  sc.TotalSubordinates > 0
ORDER  BY e.Name ASC;
