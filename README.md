# To-Do List App

This is a simple To-Do List application built using Flask for the backend, SQLite as the database, and a small frontend with HTML and JavaScript.

## Purpose
The main goal of this project is to practice:
- Working with databases (SQLite).  
- Linking the backend (Flask) with the frontend.
- Building a functional full-stack application.
- alson CRUD operations

## Features
- Add, update, and delete tasks.
- Store tasks persistently using SQLite.
- Interactive user interface with basic HTML and JavaScript.

## Technologies Used
- **Flask**: Backend framework.
- **SQLite**: Lightweight database for data storage.
- **HTML & JavaScript**: Frontend for user interaction.

## File Structure
The project follows a simple and organized structure:

```
To-do-list-app/
│
├── static/
│   └── main.js         # JavaScript for frontend interactivity
│
├── templates/
│   └── index.html      # HTML template for the app
│
├── app.py              # Main Flask application
├── requirements.txt    # Dependencies for the project
├── database.db         # SQLite database file
└── README.md           # Project documentation
```

### Explanation
- **`static/`**: Contains static files like JavaScript, CSS, or images.
- **`templates/`**: Stores HTML templates for rendering views.
- **`app.py`**: The entry point of the application, handling routes and logic.
- **`requirements.txt`**: Lists the Python dependencies for easy setup.
- **`database.db`**: SQLite database file for storing tasks.
- **`README.md`**: Documentation for the project.

This structure is simple and adheres to common best practices for small Flask projects.

This project serves as a learning exercise to enhance full-stack development skills.

app.py is the main Flask application file that contains all the backend logic, including connecting to the SQLite database, handling requests from the frontend, and defining API endpoints

task.db is the SQLite database file that stores my To-Do List items. When you add, remove, or retrieve tasks, this file is updated accordingly.

Static Folder holds all my static files like CSS and JavaScript.

script.js file is the JavaScript file which handles dynamic interactions on my webpage, such as making API calls to the Flask backend.

i have used flask for my backend because:

routing--- Flask makes it easy to define URL routes that correspond to actions in your application (e.g., getting tasks, adding tasks, etc.).

Flask can handle HTTP requests (GET, POST, DELETE, etc.) coming from the frontend, making it easier to manage interactions between the user interface and the database.

