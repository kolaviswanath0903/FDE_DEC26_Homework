\# Week 2 Homework: Expense Claims API



\## Part G: Answers



\### Q1. Row 7 has no employee. Pydantic accepts it, but the service marks it INVALID. Why?



Pydantic checks the input structure and data types. The employee field is optional, so None is allowed.



The service layer applies the business rules and marks an expense as INVALID when the employee name is missing.



\### Q2. If PostgreSQL is replaced with another database, which files change and which stay the same?



database.py must change to establish the new database connection, while repository.py must adapt its SQL queries and database operations. seed\_db.py may also require changes.



service.py and models.py can remain unchanged. main.py should also remain unchanged if the repository functions maintain the same interfaces.



\### Q3. Why use WHERE id = %s with a tuple instead of putting the ID into an SQL f-string?



%s placeholders pass values separately from SQL statements, helping prevent SQL injection.



For example, cursor.execute("SELECT \* FROM expenses WHERE id = %s", (expense\_id,)) is safer than directly inserting user input into SQL using an f-string.

