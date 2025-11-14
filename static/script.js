

async function fetchTasks() {
    const response = await fetch('/tasks');
    const tasks = await response.json();
    const taskList = document.getElementById('taskList');
    taskList.innerHTML = '';
    tasks.forEach(task => {
        const li = document.createElement('li');
        li.textContent = task.task; // Display task text
        li.onclick = () => removeTask(task.id); // Set onclick to remove task
        taskList.appendChild(li);
    });
}

async function addTask() {
    const taskInput = document.getElementById('taskInput');
    const task = taskInput.value;
    await fetch('/tasks', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ task }) // Send task in JSON format
    });
    taskInput.value = '';
    fetchTasks(); // Refresh task list
}

async function removeTask(taskId) {
    await fetch(`/tasks/${taskId}`, {
        method: 'DELETE'
    });
    fetchTasks(); // Refresh task list
}

// Initial fetch to load tasks
window.onload = fetchTasks;