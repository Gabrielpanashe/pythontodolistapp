from flask import Flask, jsonify, request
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