// DOM Elements
const taskInput = document.getElementById('taskInput');
const priorityInput = document.getElementById('priorityInput');
const dueDateInput = document.getElementById('dueDateInput');
const taskList = document.getElementById('taskList');
const emptyState = document.getElementById('emptyState');

// Initial load
window.onload = function () {
    fetchTasks();
    requestNotificationPermission();
    // Check for due tasks every minute
    setInterval(checkDueTasks, 60000);
};

function requestNotificationPermission() {
    if ('Notification' in window && Notification.permission !== 'granted') {
        Notification.requestPermission();
    }
}

function checkDueTasks() {
    if (Notification.permission !== 'granted') return;

    // We already have tasks in memory if we fetched them? 
    // Ideally we should fetch or use a global variable. Let's fetch to be safe/fresh.
    fetch('/tasks')
        .then(res => res.json())
        .then(tasks => {
            const today = new Date().toISOString().split('T')[0];

            tasks.forEach(task => {
                if (!task.completed && task.due_date === today) {
                    showNotification(`Task Due Today: ${task.task}`, 'High priority task!');
                }
            });
        });
}

function showNotification(title, body) {
    // Check if we already notified recently to avoid spam? 
    // For simplicity, just show it. The browser often debounces.
    new Notification('To-Do App', {
        body: title,
        icon: '/static/background.png' // Use our cool background as icon? or just default
    });
}

// Fetch and Render Tasks
async function fetchTasks() {
    try {
        const response = await fetch('/tasks');
        const tasks = await response.json();
        renderTasks(tasks);
    } catch (error) {
        console.error('Error fetching tasks:', error);
    }
}

function renderTasks(tasks) {
    taskList.innerHTML = '';

    if (tasks.length === 0) {
        emptyState.style.display = 'block';
    } else {
        emptyState.style.display = 'none';
        tasks.forEach(task => {
            const li = createTaskElement(task);
            taskList.appendChild(li);
        });
    }
}

function createTaskElement(task) {
    const li = document.createElement('li');
    li.className = `task-item ${task.completed ? 'completed' : ''} priority-${task.priority}`;
    li.dataset.id = task.id;

    // Left side container (Checkbox + Text)
    const leftDiv = document.createElement('div');
    leftDiv.className = 'task-left';

    // Checkbox
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.className = 'task-checkbox';
    checkbox.checked = task.completed;
    checkbox.onchange = () => toggleTask(task.id);

    // Content Container
    const contentDiv = document.createElement('div');
    contentDiv.className = 'task-content';

    // Text Span
    const span = document.createElement('span');
    span.className = 'task-text';
    span.textContent = task.task;

    // Metadata (Date)
    const metaDiv = document.createElement('div');
    metaDiv.className = 'task-meta';

    // Priority Badge
    const priorityBadge = document.createElement('span');
    priorityBadge.className = `badge badge-${task.priority}`;
    priorityBadge.textContent = task.priority.charAt(0).toUpperCase() + task.priority.slice(1);
    metaDiv.appendChild(priorityBadge);

    if (task.due_date) {
        const dateSpan = document.createElement('span');
        dateSpan.className = 'date-tag';
        dateSpan.innerHTML = `<i class="far fa-calendar-alt"></i> ${formatDate(task.due_date)}`;
        metaDiv.appendChild(dateSpan);
    }

    contentDiv.appendChild(span);
    contentDiv.appendChild(metaDiv);

    leftDiv.appendChild(checkbox);
    leftDiv.appendChild(contentDiv);

    // Actions Container
    const actions = document.createElement('div');
    actions.className = 'actions';

    // Edit Button
    const editBtn = document.createElement('button');
    editBtn.className = 'action-btn edit-btn';
    editBtn.innerHTML = '<i class="fas fa-pen"></i>';
    editBtn.title = 'Edit Task';
    editBtn.onclick = () => enableEditMode(li, task);

    // Delete Button
    const deleteBtn = document.createElement('button');
    deleteBtn.className = 'action-btn delete-btn';
    deleteBtn.innerHTML = '<i class="fas fa-trash"></i>';
    deleteBtn.title = 'Delete Task';
    deleteBtn.onclick = () => removeTask(task.id);

    actions.appendChild(editBtn);
    actions.appendChild(deleteBtn);

    li.appendChild(leftDiv);
    li.appendChild(actions);

    return li;
}

function formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
}

// Add Task
async function addTask() {
    const text = taskInput.value.trim();
    if (!text) return;

    const priority = priorityInput.value;
    const dueDate = dueDateInput.value;

    try {
        const response = await fetch('/tasks', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                task: text,
                priority: priority,
                due_date: dueDate
            })
        });

        if (response.ok) {
            taskInput.value = '';
            dueDateInput.value = '';
            priorityInput.value = 'medium'; // Reset to default
            fetchTasks();
        }
    } catch (error) {
        console.error('Error adding task:', error);
    }
}

// Remove Task
async function removeTask(id) {
    try {
        await fetch(`/tasks/${id}`, { method: 'DELETE' });
        fetchTasks();
    } catch (error) {
        console.error('Error removing task:', error);
    }
}

// Toggle Task Completion
async function toggleTask(id) {
    try {
        await fetch(`/tasks/${id}/toggle`, { method: 'PUT' });
        fetchTasks(); // Refresh to re-order if needed or just update styles
    } catch (error) {
        console.error('Error toggling task:', error);
    }
}

// Enable Edit Mode
function enableEditMode(li, task) {
    const contentDiv = li.querySelector('.task-content');
    const span = contentDiv.querySelector('.task-text');

    // Create input
    const input = document.createElement('input');
    input.type = 'text';
    input.value = task.task;
    input.className = 'edit-input';

    // Replace text with input, hide meta for a moment? Or just insert input
    // Simpler: Replace entire contentDiv content with input temporarily?
    // Let's replace just the span for visual consistency, but make input full width
    contentDiv.replaceChild(input, span);
    input.focus();

    // Handle saving
    const saveEdit = async () => {
        const newText = input.value.trim();
        if (newText && newText !== task.task) {
            await updateTask(task.id, newText);
        } else {
            // Revert
            contentDiv.replaceChild(span, input);
        }
    };

    input.addEventListener('blur', saveEdit);
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            input.blur();
        }
    });
}

// Update Task Text
async function updateTask(id, newText) {
    try {
        await fetch(`/tasks/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ task: newText })
        });
        fetchTasks();
    } catch (error) {
        console.error('Error updating task:', error);
    }
}

// Clear All Tasks (Optional feature requested in original HTML)
async function clearTasks() {
    if (!confirm('Are you sure you want to delete all tasks?')) return;

    // We didn't make a bulk delete endpoint, so we'll just delete them one by one for now
    // or we could add a new endpoint. For simplicity, let's fetch IDs and delete.
    const response = await fetch('/tasks');
    const tasks = await response.json();

    for (const task of tasks) {
        await fetch(`/tasks/${task.id}`, { method: 'DELETE' });
    }
    fetchTasks();
}
