import requests
import json

def call_ollama_with_tools(messages, tools=None, model="qwen3:4b", temperature=0.7):
    """
    Call Ollama API with function calling/tools support
    """
    url = "http://127.0.0.1:11434/api/chat"

    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature
        }
    }

    # Add tools if provided
    if tools:
        payload["tools"] = tools

    try:
        print(f"Sending request to {url} with {len(tools) if tools else 0} tools...")
        response = requests.post(url, json=payload, timeout=150)
        response.raise_for_status()

        result = response.json()
        return result

    except requests.exceptions.Timeout:
        return {"error": "Request timed out. The model might be taking too long to respond."}
    except requests.exceptions.ConnectionError:
        return {"error": "Could not connect to Ollama. Make sure Ollama is running on 127.0.0.1:11434"}
    except requests.exceptions.RequestException as e:
        return {"error": f"Error making request: {e}"}
    except json.JSONDecodeError:
        return {"error": "Invalid JSON response from Ollama"}

# Tool function implementations
def get_all_tasks():
    """Tool function: Get all todo tasks"""
    try:
        response = requests.get("http://localhost:5001/api/tasks", timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        return {"error": "Could not connect to todo API. Make sure the API server is running on localhost:5001"}
    except Exception as e:
        return {"error": f"Error fetching tasks: {e}"}

def get_tasks_by_priority(priority):
    """Tool function: Get tasks filtered by priority"""
    try:
        response = requests.get(f"http://localhost:5001/api/tasks/priority/{priority}", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Error fetching tasks by priority: {e}"}

def get_tasks_by_category(category):
    """Tool function: Get tasks filtered by category"""
    try:
        response = requests.get(f"http://localhost:5001/api/tasks/category/{category}", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Error fetching tasks by category: {e}"}

def complete_task(task_id):
    """Tool function: Mark a task as completed"""
    try:
        response = requests.post(f"http://localhost:5001/api/tasks/{task_id}/complete", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Error completing task: {e}"}

def get_specific_task(task_id):
    """Tool function: Get a specific task by ID"""
    try:
        response = requests.get(f"http://localhost:5001/api/tasks/{task_id}", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Error fetching task: {e}"}

# Tool schemas for Ollama
TODO_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_all_tasks",
            "description": "Get all todo tasks for today",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_tasks_by_priority",
            "description": "Get tasks filtered by priority level (high, medium, low)",
            "parameters": {
                "type": "object",
                "properties": {
                    "priority": {
                        "type": "string",
                        "description": "Priority level to filter by",
                        "enum": ["high", "medium", "low"]
                    }
                },
                "required": ["priority"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_tasks_by_category",
            "description": "Get tasks filtered by category (work, personal, health, learning)",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {
                        "type": "string",
                        "description": "Category to filter by",
                        "enum": ["work", "personal", "health", "learning"]
                    }
                },
                "required": ["category"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Mark a specific task as completed",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to complete"
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_specific_task",
            "description": "Get details of a specific task by its ID",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "integer",
                        "description": "The ID of the task to retrieve"
                    }
                },
                "required": ["task_id"]
            }
        }
    }
]

# Tool execution mapping
TOOL_FUNCTIONS = {
    "get_all_tasks": get_all_tasks,
    "get_tasks_by_priority": get_tasks_by_priority,
    "get_tasks_by_category": get_tasks_by_category,
    "complete_task": complete_task,
    "get_specific_task": get_specific_task
}

def execute_tool_call(tool_call):
    """Execute a tool call and return the result"""
    function_name = tool_call.get("function", {}).get("name")
    function_args = tool_call.get("function", {}).get("arguments", {})

    if function_name in TOOL_FUNCTIONS:
        try:
            # Parse arguments if they're a string
            if isinstance(function_args, str):
                function_args = json.loads(function_args)

            # Call the function with arguments
            if function_args:
                result = TOOL_FUNCTIONS[function_name](**function_args)
            else:
                result = TOOL_FUNCTIONS[function_name]()

            return {
                "tool_call_id": tool_call.get("id"),
                "role": "tool",
                "name": function_name,
                "content": json.dumps(result)
            }
        except Exception as e:
            return {
                "tool_call_id": tool_call.get("id"),
                "role": "tool",
                "name": function_name,
                "content": json.dumps({"error": f"Error executing {function_name}: {str(e)}"})
            }
    else:
        return {
            "tool_call_id": tool_call.get("id"),
            "role": "tool",
            "name": function_name,
            "content": json.dumps({"error": f"Unknown function: {function_name}"})
        }

def chat_with_tools(user_message):
    """
    Main chat function that handles tool calling workflow
    """
    messages = [
        {
            "role": "system",
            "content": """
You are an AI Task Planning Assistant with access to a todo task management system.
You can help users with their daily tasks by:

1. Retrieving and analyzing their todo tasks
2. Providing intelligent task planning and prioritization
3. Helping them complete tasks
4. Filtering tasks by priority or category
5. Offering productivity advice

You have access to several tools to interact with the todo system:
- get_all_tasks(): Get all tasks for today
- get_tasks_by_priority(priority): Get tasks by priority (high, medium, low)
- get_tasks_by_category(category): Get tasks by category (work, personal, health, learning)
- complete_task(task_id): Mark a task as completed
- get_specific_task(task_id): Get details of a specific task

Use these tools when you need to access or modify task data. Always check what tasks exist before giving advice.
Be proactive in using the tools to provide helpful, personalized recommendations.
"""
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    print(f"🤖 Processing: {user_message}")
    print("-" * 60)

    # Keep track of conversation
    conversation_messages = messages.copy()

    while True:
        # Call Ollama with tools
        response = call_ollama_with_tools(conversation_messages, TODO_TOOLS)

        if "error" in response:
            print(f"❌ Error: {response['error']}")
            break

        assistant_message = response.get("message", {})
        conversation_messages.append(assistant_message)

        # Check if assistant wants to use tools
        tool_calls = assistant_message.get("tool_calls", [])

        if tool_calls:
            print(f"🔧 Assistant is using {len(tool_calls)} tool(s)...")

            # Execute each tool call
            for tool_call in tool_calls:
                function_name = tool_call.get("function", {}).get("name")
                print(f"   📋 Calling: {function_name}")

                tool_result = execute_tool_call(tool_call)
                conversation_messages.append(tool_result)

            # Continue the conversation with tool results
            continue
        else:
            # No more tool calls, return final response
            final_content = assistant_message.get("content", "No response received")
            print("💬 Assistant Response:")
            print("=" * 60)
            print(final_content)
            break

def main():
    """
    Main function demonstrating tool-based integration
    """
    print("🚀 Smart Task Assistant - Ollama with Todo Tools")
    print("=" * 60)
    print("The AI assistant now has access to your todo tasks as tools!")
    print("It can dynamically fetch, filter, and manage your tasks as needed.\n")

    # Example interactions
    examples = [
        "What are my tasks for today? Help me prioritize them.",
        "Show me only my high priority tasks and suggest a plan.",
        "What work-related tasks do I have? Should I focus on any particular one?",
        "I want to be productive today. What's the most important thing I should work on?"
    ]

    print("Example queries you can try:")
    for i, example in enumerate(examples, 1):
        print(f"{i}. {example}")

    print("\n" + "="*60)

    # Interactive mode
    while True:
        try:
            user_input = input("\n💭 Ask me about your tasks (or 'quit' to exit): ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("👋 Goodbye!")
                break
            if user_input:
                print()
                chat_with_tools(user_input)
                print("\n" + "-"*60)
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == '__main__':
    main()
