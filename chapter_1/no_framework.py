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


def generate_customer_reply_chain(customer_feedback: str) -> str:
    """
    Orchestrates the prompt chain to generate a reply for customer feedback.
    """
    print(f"\n--- Starting Prompt Chaining Process for Feedback ---")
    print(f"Original Feedback: '{customer_feedback}'")

    # Step 1: Detect the language of the feedback
    language_detection_instruction = "You are a multilingual expert that can identify the language used in this piece of text. Give me the language name, and nothing else. If the text is written in Chinese, please differentiate Traditional Chinese and Simplified Chinese."
    detected_language = call_llm(language_detection_instruction, customer_feedback)
    print(f"Detected Language: {detected_language}")

    # Step 2: Analyze sentiment and topic
    sentiment_analysis_instruction = "You are a sentiment analysis assistant who can identify the sentiment and topic of feedback and return the JSON output { \"sentiment\": string, \"topic\": string }. When the sentiment is positive, return 'POSITIVE', is neutral, return 'NEUTRAL', is negative, return 'NEGATIVE'."
    sentiment_topic_raw = call_llm(sentiment_analysis_instruction, customer_feedback, is_json_response=True)

    try:
        sentiment_topic = json.loads(sentiment_topic_raw)
        sentiment = sentiment_topic.get("sentiment", "UNKNOWN").upper()
        topic = sentiment_topic.get("topic", "general feedback")
    except json.JSONDecodeError:
        print(f"Warning: Failed to parse JSON for sentiment and topic: {sentiment_topic_raw}")
        sentiment = "UNKNOWN"
        topic = "general feedback"

    print(f"Analyzed Sentiment: {sentiment}, Topic: {topic}")

    # Step 3: Generate the final reply based on chained information
    reply_generation_instruction = "You are a professional ESG advisor, please give a short, polite reply to customer's feedback. The reply should be in the same language as the feedback and consider its sentiment and topic."
    chained_prompt_for_reply = (
        f"The customer wrote a {sentiment} feedback about {topic} in {detected_language}. "
        f"Provided feedback: '{customer_feedback}'. Generate a polite reply:"
    )
    final_reply = call_llm(reply_generation_instruction, chained_prompt_for_reply)

    return final_reply

# --- Example Usage ---
# Positive feedback example
positive_feedback = "Looking ahead, the needs of our customers will increasingly be defined by sustainable choices. ESG reporting through diginex has brought us uniformity, transparency and direction. It provides us with a framework to be able to demonstrate to all stakeholders - customers, employees, and investors - what we are doing and to be open and transparent."
print("\n" + "="*80)
print("Processing Positive Feedback:")
generated_positive_reply = generate_customer_reply_chain(positive_feedback)
print("\n--- Final Reply (Positive Feedback) ---")
print(generated_positive_reply)

# Negative feedback example
negative_feedback = "Your service was terrible and the product arrived broken. I am very disappointed and expect a refund immediately."
print("\n" + "="*80)
print("Processing Negative Feedback:")
generated_negative_reply = generate_customer_reply_chain(negative_feedback)
print("\n--- Final Reply (Negative Feedback) ---")
print(generated_negative_reply)
print("="*80 + "\n")