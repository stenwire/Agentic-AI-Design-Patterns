import os
import requests
import json
import dotenv


dotenv.load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY_HERE")
OPENAI_CHAT_ENDPOINT = "https://api.openai.com/v1/chat/completions"
# Using a cost-effective and capable model for demonstration
LLM_MODEL = "gpt-3.5-turbo"

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {OPENAI_API_KEY}"
}

def call_llm(system_instruction: str, user_prompt: str, is_json_response: bool = False) -> str:
    """
    Simulates an API call to a ChatGPT-like model.
    In a real application, this function would make an HTTP request.
    """
    messages = [
        {"role": "system", "content": system_instruction},
        {"role": "user", "content": user_prompt}
    ]

    payload = {
        "model": LLM_MODEL,
        "messages": messages,
        "temperature": 0.5, # Controls randomness: lower for more deterministic, higher for more creative
        "max_tokens": 500   # Limits the length of the generated response
    }

    if is_json_response:
        payload["response_format"] = {"type": "json_object"}

    print(f"\n--- LLM Call Initiated ---")
    print(f"System: {system_instruction[:100]}...")
    print(f"User: {user_prompt[:150]}...")

    try:
        response = requests.post(OPENAI_CHAT_ENDPOINT, headers=headers, json=payload)
        response.raise_for_status()
        response_data = response.json()
        llm_output = response_data['choices'][0]['message']['content']
        return llm_output

    except requests.exceptions.RequestException as e:
        print(f"API Error: {e}")
        return f"Error: {e}"
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return f"Error: {e}"


def handle_booking_enquiry(enquiry: str) -> str:
    """
    Handles a booking enquiry by generating a polite response.
    """
    print(f"\n--- Handling Booking Enquiry ---")
    response = "This is a placeholder response for booking enquiries."
    return response


def handle_inventory_query(query: str) -> str:
    """
    Handles an inventory query by generating a polite response.
    """
    print(f"\n--- Handling Inventory Query ---")
    response = "This is a placeholder response for inventory queries."
    return response


def handle_unclassified_query(query: str) -> str:
    """
    Handles an unclassified query by generating a polite response.
    """
    print(f"\n--- Handling Unclassified Query ---")
    response = "This is a placeholder response for unclassified queries."
    return response


def orchestrator(user_input: str) -> str:
    """
    Orchestrates the classification and response generation for user input.
    """
    print(f"\n--- Orchestration Started ---")
    print(f"User Input: '{user_input}'")

    # Step 1: Classify the input
    classification_instruction = "You are an expert classifier that can categorize customer queries into 'booking', 'inventory', or 'unclassified'. Respond with only one of these categories."
    category = call_llm(classification_instruction, user_input).strip().lower()
    print(f"Classified Category: {category}")

    # Step 2: Route to the appropriate handler based on classification
    if category == "booking":
        return handle_booking_enquiry(user_input)
    elif category == "inventory":
        return handle_inventory_query(user_input)
    else:
        return handle_unclassified_query(user_input)


def main():
    while True:
        user_input = input("\nEnter your query (or 'exit' to quit): ")
        if user_input.lower() == 'exit':
            break
        response = orchestrator(user_input)
        print(f"\n--- Final Response ---\n{response}")


if __name__ == "__main__":
    sample_queries = [
        "I would like to book a table for two at 7 PM tomorrow.",
        "How many tables are available?",
        "I have a question about my account.",
        "I want to reserve a spot for a party of four next Friday.",
    ]
    main()
