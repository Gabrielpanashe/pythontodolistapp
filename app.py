

from flask import Flask, jsonify, request, render_template
"""
app.py - Flask + SQLite To-Do List API
This module implements a small Flask web application that stores and serves
to-do tasks using a local SQLite database. It provides a minimal REST-like API
and a root route to serve a frontend page.
High-level behavior:
- When the module is executed as a script, it ensures the tasks table exists
    in a local SQLite database file named "tasks.db" and then starts the Flask
    development server.
- The application exposes three API endpoints:
    - GET    /tasks          -> return all tasks as JSON
    - POST   /tasks          -> accept JSON payload {"task": "<text>"} and add a new task
    - DELETE /tasks/<int:id> -> delete a task by its integer id
- The root route ('/') renders an HTML template (index.html) expected to live
    in the "templates" folder of the Flask application.
Notes and operational details:
- The app uses Python's built-in sqlite3 module and opens a new connection
    inside each request-handling function. Connections are committed and closed
    explicitly to persist changes and avoid leaving open file handles.
- The database file "tasks.db" is created in the current working directory
    where the process is run. In production or multi-user contexts, prefer an
    absolute path or a proper database server.
- The Flask app runs with debug=True when run directly; this is convenient for
    development but should be disabled in production and replaced by a production
    WSGI server (e.g., gunicorn, uWSGI).
- Error handling and input validation are minimal in this example. For robustness:
    - Validate and sanitize incoming JSON payloads (presence and length of "task").
    - Use try/except to catch and respond to database errors.
    - Return appropriate HTTP status codes (e.g., 201 for created, 400 for bad input,
        404 for missing resource).
- Concurrency: the default sqlite3 connection is not safe to share across
    threads. Because a new connection is created for each request here, that is
    acceptable for simple workloads. For higher concurrency consider using a
    connection pool, applying check_same_thread=False carefully, or moving to a
    server-grade database.
"""
"""
connect_db()
Return value:
- sqlite3.Connection object connected to the local "tasks.db" SQLite database.
Behavior and rationale:
- This helper function centralizes the logic to obtain a new SQLite connection.
    It returns a fresh connection which the caller is responsible for closing.
- Keeping a small, short-lived connection per request simplifies lifetime
    management: the code opens a connection, creates a cursor, performs the
    desired operations, commits if needed, and closes the connection.
- If you need nicer row access notation (e.g., dict-like rows) you can set
    connection.row_factory = sqlite3.Row after obtaining the connection.
- Be mindful of the path: 'tasks.db' is a relative path. For production use an
    absolute path or configuration parameter.
"""
"""
Purpose:
- Ensure the tasks table exists in the SQLite database before the app starts
    handling requests.
What it does:
- Opens a connection to the database (via connect_db()).
- Executes a CREATE TABLE IF NOT EXISTS statement to ensure the "tasks" table
    with columns:
        - id    : INTEGER PRIMARY KEY AUTOINCREMENT
        - task  : TEXT NOT NULL
    is present in the database file.
- Commits the transaction so the DDL change is persisted.
- Closes the connection.
Notes:
- Using IF NOT EXISTS allows this function to be safely called multiple times.
- The schema is intentionally simple: an auto-incrementing integer id and a
    non-null text field for task content. If you need timestamps, completion
    flags, or owner/user relationships, extend the schema accordingly.
"""
"""
index()
Flask view for route '/'.
Behavior:
- Renders and returns the 'index.html' template using Flask's render_template.
- The template should be placed under the "templates" directory (Flask's
    default template folder).
- The template is expected to provide the front-end UI (HTML/JS/CSS) that
    interacts with the API endpoints (/tasks) to display, add, and delete tasks.
Notes:
- render_template will automatically look up the template and may raise a
    TemplateNotFound error if the file is missing. Handle or log that error in a
    real application as needed.
"""
"""
get_tasks()
Flask view for route GET /tasks.
Behavior:
- Open a new database connection.
- Execute "SELECT * FROM tasks" to retrieve all rows from the tasks table.
- Use cursor.fetchall() to obtain a list of tuples (id, task).
- Close the connection to free resources.
- Convert the list of tuples into a list of dictionaries in the form:
        [{"id": <id>, "task": "<task text>"}, ...]
- Return the result as a JSON response using Flask's jsonify helper.
Important implementation details:
- Because the example uses SELECT * without ORDER BY, the order of returned
    tasks is not guaranteed; add an ORDER BY clause (e.g., ORDER BY id ASC) if a
    deterministic ordering is required.
- For large datasets, consider pagination (limit/offset) instead of returning
    all records at once.
- Consider returning appropriate HTTP status codes and wrapping responses with
    error handling for database exceptions.
"""
"""
add_task()
Flask view for route POST /tasks.
API contract:
- Expects a JSON request body with a key "task" containing the task text, e.g.:
        {"task": "Buy milk"}
Behavior:
- Extract the value using request.json.get('task').
- Open a database connection and insert the new task:
        INSERT INTO tasks (task) VALUES (?)
    using a parameterized query to avoid SQL injection.
- Commit the transaction and close the connection.
- Return a JSON object indicating success: {"success": True}.
Notes and improvements:
- This function currently assumes the JSON body exists and contains the "task"
    key. In production, validate the input and return 400 Bad Request if missing.
- Consider returning the created resource with its new id and a 201 status:
        {"id": <new_id>, "task": "<text>"}
    You can obtain the last inserted id from cursor.lastrowid before closing.
- Always use parameterized queries (as done here) to prevent SQL injection.
- Sanitize or enforce a maximum length on the task text to avoid storage or
    application issues.
"""
"""
remove_task(task_id)
Flask view for route DELETE /tasks/<int:task_id>.
Behavior:
- Given a task_id path parameter, open a database connection.
- Execute a parameterized DELETE statement:
        DELETE FROM tasks WHERE id = ?
- Commit the transaction and close the connection.
- Return {"success": True}.
Notes and recommended improvements:
- Currently the function does not verify whether a row was actually deleted.
    For better feedback, check cursor.rowcount after executing the DELETE:
        - If rowcount == 0, return a 404 Not Found to indicate the id did not exist.
        - Otherwise, return 200 OK (or 204 No Content) to indicate success.
- Returning consistent and meaningful HTTP status codes improves API client
    behavior and debugging.
- Consider soft-deletes (e.g., a 'deleted' boolean) if you want recoverability.
"""
"""
if __name__ == '__main__' block
What it does:
- Calls create_table() to ensure the database schema exists before serving.
- Starts Flask's built-in development server using app.run(debug=True).
Important operational guidance:
- debug=True enables the interactive debugger and automatic code reload.
    Never enable debug mode in production: it can leak sensitive information and
    allow arbitrary code execution if misconfigured.
- For production deployment, use a dedicated WSGI server (gunicorn, uWSGI,
    etc.) and run with debug disabled. Also consider environment-based
    configuration, logging, and more robust exception handling.
"""
import sqlite3

app = Flask(__name__)

def connect_db():
    """Connect to the SQLite database."""
    return sqlite3.connect('tasks.db')

def create_table():
    """Create tasks table if it doesn't already exist."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
    
@app.route('/')
def index():
    """Render the main page."""
    return render_template('index.html')


@app.route('/tasks', methods=['GET'])
def get_tasks():
    """Retrieve all tasks from the database."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM tasks')
    tasks = cursor.fetchall()
    conn.close()
    # Format the tasks into a list of dictionaries
    task_list = [{'id': task[0], 'task': task[1]} for task in tasks]
    return jsonify(task_list)

@app.route('/tasks', methods=['POST'])
def add_task():
    """Add a new task to the database."""
    task = request.json.get('task')
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO tasks (task) VALUES (?)', (task,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def remove_task(task_id):
    """Remove a task from the database using its ID."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    create_table()
    app.run(debug=True)