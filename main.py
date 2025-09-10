import requests
import json

def call_ollama(messages, model="qwen3:4b", temperature=0.7):
    """
    Call the local Ollama API with messages array and temperature (similar to OpenAI API)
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

    try:
        print(f"Sending request to {url}...")
        response = requests.post(url, json=payload, timeout=150)
        response.raise_for_status()

        result = response.json()
        return result.get('message', {}).get('content', 'No response received')

    except requests.exceptions.Timeout:
        return "Error: Request timed out. The model might be taking too long to respond."
    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to Ollama. Make sure Ollama is running on 127.0.0.1:11434"
    except requests.exceptions.RequestException as e:
        return f"Error making request: {e}"
    except json.JSONDecodeError:
        return "Error: Invalid JSON response from Ollama"

def main():
    """
    Main function that calls Ollama API with system and user messages (similar to OpenAI API)
    """
    # Example similar to OpenAI API with system and user roles
    messages = [
        {
            "role": "system",
            "content": """
    Use the following step-by-step instructions to respond to user inputs.
    Step 1 - The user will provide you with text. Answer any questions in 
    the text in one sentence with a prefix that says 'Answer: '.

    Step 2 - Translate the Answer from Step 1 into a dad joke,
     with a prefix that says 'Dad Joke: '."""
        },
        {
            "role": "user",
            "content": "What is machine learning?"
        }
    ]

    temperature = 0.5
    model = "qwen3:4b"

    print(f"Calling Ollama API with {model} model...")
    print(f"Temperature: {temperature}")
    print(f"Messages: {messages}")
    print("-" * 50)

    response = call_ollama(messages, model=model, temperature=temperature)
    print(f"Response: {response}")

if __name__ == '__main__':
    main()
