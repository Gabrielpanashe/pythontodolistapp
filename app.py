
from flask import Flask, jsonify, request, render_template
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
DB_NAME = 'tasks.db'

def connect_db():
    """Connect to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries/objects
    return conn

def init_db():
    """Initialize the database and handle migrations if needed."""
    try:
        conn = connect_db()
        cursor = conn.cursor()
        
        # Check if table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='tasks'")
        table_exists = cursor.fetchone()
        
        if not table_exists:
            cursor.execute('''
                CREATE TABLE tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task TEXT NOT NULL,
                    completed BOOLEAN NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    priority TEXT DEFAULT 'medium',
                    due_date TEXT
                )
            ''')
        else:
            # Check for missing columns (migration)
            cursor.execute('PRAGMA table_info(tasks)')
            columns = [info[1] for info in cursor.fetchall()]
            
            # Migration: Add completed
            if 'completed' not in columns:
                cursor.execute('ALTER TABLE tasks ADD COLUMN completed BOOLEAN NOT NULL DEFAULT 0')
                
            # Migration: Add created_at (Fix: Accessing datetime in Python to avoid non-constant default error in SQLite ALTER)
            if 'created_at' not in columns:
                cursor.execute('ALTER TABLE tasks ADD COLUMN created_at TIMESTAMP')
                # Update existing records to have a timestamp
                now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                cursor.execute('UPDATE tasks SET created_at = ? WHERE created_at IS NULL', (now,))
                
            # Migration: Add priority
            if 'priority' not in columns:
                cursor.execute("ALTER TABLE tasks ADD COLUMN priority TEXT DEFAULT 'medium'")
                
            # Migration: Add due_date
            if 'due_date' not in columns:
                cursor.execute('ALTER TABLE tasks ADD COLUMN due_date TEXT')
                
        conn.commit()
    except Exception as e:
        print(f"Database error: {e}")
    finally:
        if conn:
            conn.close()

@app.route('/', methods=['GET'])
def index():
    """Render the main page."""
    return render_template('index.html')

@app.route('/tasks', methods=['GET'])
def get_tasks():
    """Retrieve all tasks from the database."""
    conn = connect_db()
    cursor = conn.cursor()
    # Sort by completed (asc), then priority (custom order ideally, but text works: high < medium works? no. Logic in frontend or complex SQL. 
    # simple sort: completed, then created desc)
    # Let's do a simple sort for now
    cursor.execute('SELECT * FROM tasks ORDER BY completed ASC, created_at DESC')
    tasks = cursor.fetchall()
    conn.close()
    
    task_list = []
    for task in tasks:
        task_list.append({
            'id': task['id'],
            'task': task['task'],
            'completed': bool(task['completed']),
            'created_at': task['created_at'],
            'priority': task['priority'] if 'priority' in task.keys() else 'medium',
            'due_date': task['due_date'] if 'due_date' in task.keys() else ''
        })
    return jsonify(task_list)

@app.route('/tasks', methods=['POST'])
def add_task():
    """Add a new task to the database."""
    data = request.json
    task_text = data.get('task')
    priority = data.get('priority', 'medium')
    due_date = data.get('due_date', '')
    
    if not task_text:
        return jsonify({'error': 'Task text is required'}), 400

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO tasks (task, priority, due_date) VALUES (?, ?, ?)', (task_text, priority, due_date))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    
    return jsonify({'success': True, 'id': new_id})

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def remove_task(task_id):
    """Remove a task from the database using its ID."""
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    
    if deleted:
        return jsonify({'success': True})
    return jsonify({'error': 'Task not found'}), 404

@app.route('/tasks/<int:task_id>/toggle', methods=['PUT'])
def toggle_task(task_id):
    """Toggle the completed status of a task."""
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT completed FROM tasks WHERE id = ?', (task_id,))
    result = cursor.fetchone()
    
    if result is None:
        conn.close()
        return jsonify({'error': 'Task not found'}), 404
        
    new_status = not result['completed']
    cursor.execute('UPDATE tasks SET completed = ? WHERE id = ?', (new_status, task_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'completed': new_status})

@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """Update task text."""
    data = request.json
    new_text = data.get('task')
    
    if not new_text:
        return jsonify({'error': 'Task text is required'}), 400
        
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE tasks SET task = ? WHERE id = ?', (new_text, task_id))
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    
    if updated:
        return jsonify({'success': True})
    return jsonify({'error': 'Task not found'}), 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True)