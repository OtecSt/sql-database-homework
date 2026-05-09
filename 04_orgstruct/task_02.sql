-- =========================================================
-- БД 4. Задача 2.
-- То же, что задача 1, плюс:
--   TotalTasks         — число задач у сотрудника.
--   TotalSubordinates  — число ПРЯМЫХ подчинённых (не рекурсивно).
-- =========================================================

WITH RECURSIVE subs AS (
    SELECT EmployeeID, Name, ManagerID, DepartmentID, RoleID
    FROM   Employees
    WHERE  EmployeeID = 1
    UNION ALL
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
    SELECT AssignedTo                                   AS EmployeeID,
           STRING_AGG(TaskName, ', ' ORDER BY TaskName) AS TaskNames,
           COUNT(*)                                     AS TotalTasks
    FROM   Tasks
    WHERE  AssignedTo IS NOT NULL
    GROUP  BY AssignedTo
),
direct_subs AS (
    SELECT ManagerID, COUNT(*) AS TotalSubordinates
    FROM   Employees
    WHERE  ManagerID IS NOT NULL
    GROUP  BY ManagerID
)
SELECT s.EmployeeID,
       s.Name                                  AS EmployeeName,
       s.ManagerID,
       d.DepartmentName,
       r.RoleName,
       dp.ProjectNames,
       et.TaskNames,
       COALESCE(et.TotalTasks, 0)              AS TotalTasks,
       COALESCE(ds.TotalSubordinates, 0)       AS TotalSubordinates
FROM   subs           s
LEFT   JOIN Departments   d  ON d.DepartmentID = s.DepartmentID
LEFT   JOIN Roles         r  ON r.RoleID       = s.RoleID
LEFT   JOIN dept_projects dp ON dp.DepartmentID = s.DepartmentID
LEFT   JOIN emp_tasks     et ON et.EmployeeID  = s.EmployeeID
LEFT   JOIN direct_subs   ds ON ds.ManagerID   = s.EmployeeID
ORDER  BY s.Name ASC;
