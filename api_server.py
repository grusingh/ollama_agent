from flask import Flask, jsonify, request
from datetime import datetime
import json

app = Flask(__name__)

# Sample todo tasks data - in a real app, this would be stored in a database
SAMPLE_TASKS = [
    {
        "id": 1,
        "title": "Review quarterly reports",
        "description": "Analyze Q3 financial reports and prepare summary",
        "priority": "high",
        "estimated_time": "2 hours",
        "category": "work",
        "due_date": "2025-09-10",
        "completed": False
    },
    {
        "id": 2,
        "title": "Team standup meeting",
        "description": "Daily sync with development team",
        "priority": "medium",
        "estimated_time": "30 minutes",
        "category": "work",
        "due_date": "2025-09-10",
        "completed": False
    },
    {
        "id": 3,
        "title": "Grocery shopping",
        "description": "Buy vegetables, fruits, and household items",
        "priority": "medium",
        "estimated_time": "1 hour",
        "category": "personal",
        "due_date": "2025-09-10",
        "completed": False
    },
    {
        "id": 4,
        "title": "Exercise routine",
        "description": "30-minute workout at the gym",
        "priority": "low",
        "estimated_time": "45 minutes",
        "category": "health",
        "due_date": "2025-09-10",
        "completed": False
    },
    {
        "id": 5,
        "title": "Read technical documentation",
        "description": "Study new API documentation for upcoming project",
        "priority": "high",
        "estimated_time": "1.5 hours",
        "category": "learning",
        "due_date": "2025-09-10",
        "completed": False
    }
]

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Get all tasks for today"""
    today = datetime.now().strftime('%Y-%m-%d')
    today_tasks = [task for task in SAMPLE_TASKS if task['due_date'] == today]

    return jsonify({
        "date": today,
        "total_tasks": len(today_tasks),
        "tasks": today_tasks
    })

@app.route('/api/tasks/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """Get a specific task by ID"""
    task = next((task for task in SAMPLE_TASKS if task['id'] == task_id), None)
    if task:
        return jsonify(task)
    return jsonify({"error": "Task not found"}), 404

@app.route('/api/tasks/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    """Mark a task as completed"""
    task = next((task for task in SAMPLE_TASKS if task['id'] == task_id), None)
    if task:
        task['completed'] = True
        return jsonify({"message": f"Task {task_id} marked as completed", "task": task})
    return jsonify({"error": "Task not found"}), 404

@app.route('/api/tasks/priority/<priority>', methods=['GET'])
def get_tasks_by_priority(priority):
    """Get tasks filtered by priority (high, medium, low)"""
    filtered_tasks = [task for task in SAMPLE_TASKS if task['priority'].lower() == priority.lower()]
    return jsonify({
        "priority": priority,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks
    })

@app.route('/api/tasks/category/<category>', methods=['GET'])
def get_tasks_by_category(category):
    """Get tasks filtered by category"""
    filtered_tasks = [task for task in SAMPLE_TASKS if task['category'].lower() == category.lower()]
    return jsonify({
        "category": category,
        "count": len(filtered_tasks),
        "tasks": filtered_tasks
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "message": "Todo API is running"})

if __name__ == '__main__':
    print("Starting Todo API server on http://localhost:5001")
    print("Available endpoints:")
    print("  GET /api/tasks - Get all today's tasks")
    print("  GET /api/tasks/<id> - Get specific task")
    print("  POST /api/tasks/<id>/complete - Mark task as completed")
    print("  GET /api/tasks/priority/<priority> - Get tasks by priority")
    print("  GET /api/tasks/category/<category> - Get tasks by category")
    print("  GET /api/health - Health check")

    app.run(debug=True, host='0.0.0.0', port=5001)
