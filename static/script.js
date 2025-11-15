// This script handles the client-side logic for a to-do list application.
// It interacts with the server to fetch, add, and remove tasks dynamically.

// Function to fetch tasks from the server and display them in the task list
async function fetchTasks() {
    // Send a GET request to the '/tasks' endpoint to retrieve the list of tasks
    const response = await fetch('/tasks');
    const tasks = await response.json(); // Parse the JSON response into a JavaScript object

    // Get the HTML element with the ID 'taskList' to display the tasks
    const taskList = document.getElementById('taskList');
    taskList.innerHTML = ''; // Clear the current task list

    // Iterate over the tasks and create a list item for each task
    tasks.forEach(task => {
        const li = document.createElement('li'); // Create a new list item element
        li.textContent = task.task; // Set the text content of the list item to the task text
        li.onclick = () => removeTask(task.id); // Attach an onclick event to remove the task
        taskList.appendChild(li); // Append the list item to the task list
    });
}

// Function to add a new task to the server
async function addTask() {
    const taskInput = document.getElementById('taskInput'); // Get the input field for the task
    const task = taskInput.value; // Get the value entered by the user

    // Send a POST request to the '/tasks' endpoint with the new task data
    await fetch('/tasks', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json' // Specify that the request body is in JSON format
        },
        body: JSON.stringify({ task }) // Convert the task data into a JSON string
    });

    taskInput.value = ''; // Clear the input field
    fetchTasks(); // Refresh the task list to include the new task
}

// Function to remove a task from the server
async function removeTask(taskId) {
    // Send a DELETE request to the '/tasks/:id' endpoint to delete the task
    await fetch(`/tasks/${taskId}`, {
        method: 'DELETE'
    });

    fetchTasks(); // Refresh the task list to reflect the removal
}

// Initial fetch to load tasks when the page is loaded
window.onload = fetchTasks;

