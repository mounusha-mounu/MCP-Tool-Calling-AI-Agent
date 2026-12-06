"""Local MCP server exposing safe, read-only business tools over stdio."""
from mcp.server.fastmcp import FastMCP
from database import get_connection, initialize_database

mcp = FastMCP("Business Data Tools")


@mcp.tool()
def get_employee(employee_id: int) -> dict:
    """Get a single employee's public demo profile by employee ID."""
    if employee_id <= 0:
        return {"error": "employee_id must be a positive integer"}
    with get_connection() as conn:
        row = conn.execute(
            "SELECT employee_id, name, department, role, salary FROM employees WHERE employee_id = ?",
            (employee_id,),
        ).fetchone()
    return dict(row) if row else {"error": f"No employee found with ID {employee_id}"}


@mcp.tool()
def list_employees(department: str = "") -> list[dict]:
    """List demo employees. Optionally filter by department name."""
    with get_connection() as conn:
        if department.strip():
            rows = conn.execute(
                "SELECT employee_id, name, department, role FROM employees WHERE lower(department) = lower(?) ORDER BY employee_id LIMIT 50",
                (department.strip(),),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT employee_id, name, department, role FROM employees ORDER BY employee_id LIMIT 50"
            ).fetchall()
    return [dict(row) for row in rows]


@mcp.tool()
def department_salary_summary(department: str = "") -> dict:
    """Return employee count, average salary and total salary for a department, or all departments."""
    with get_connection() as conn:
        if department.strip():
            row = conn.execute(
                "SELECT department, COUNT(*) AS employee_count, ROUND(AVG(salary), 2) AS average_salary, SUM(salary) AS total_salary FROM employees WHERE lower(department) = lower(?) GROUP BY department",
                (department.strip(),),
            ).fetchone()
            return dict(row) if row else {"error": f"No data for department: {department}"}
        rows = conn.execute(
            "SELECT department, COUNT(*) AS employee_count, ROUND(AVG(salary), 2) AS average_salary, SUM(salary) AS total_salary FROM employees GROUP BY department ORDER BY department"
        ).fetchall()
    return {"departments": [dict(row) for row in rows]}


@mcp.tool()
def calculate(expression: str) -> dict:
    """Safely calculate a basic arithmetic expression using numbers and + - * / parentheses."""
    import ast
    import operator

    operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in operations:
            return operations[type(node.op)](evaluate(node.left), evaluate(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in operations:
            return operations[type(node.op)](evaluate(node.operand))
        raise ValueError("Only basic arithmetic is allowed")

    try:
        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree)
        return {"expression": expression, "result": result}
    except (SyntaxError, ValueError, ZeroDivisionError) as exc:
        return {"error": str(exc)}


if __name__ == "__main__":
    initialize_database()
    mcp.run(transport="stdio")
