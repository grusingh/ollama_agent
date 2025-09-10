import requests
import json

def call_ollama(prompt, model="qwen3:4b"):
    """
    Call the local Ollama API with the specified model and prompt
    """
    url = "http://127.0.0.1:11434/api/generate"

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()

        result = response.json()
        return result.get('response', 'No response received')

    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to Ollama. Make sure Ollama is running on 127.0.0.1:11434"
    except requests.exceptions.RequestException as e:
        return f"Error making request: {e}"
    except json.JSONDecodeError:
        return "Error: Invalid JSON response from Ollama"

def main():
    """
    Main function that calls Ollama API with a sample prompt
    """
    prompt = "Hello! Can you tell me a short joke?"

    print("Calling Ollama API with qwen2.5:4b model...")
    print(f"Prompt: {prompt}")
    print("-" * 50)

    response = call_ollama(prompt)
    print(f"Response: {response}")

if __name__ == '__main__':
    main()
