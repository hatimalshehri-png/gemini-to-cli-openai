"""
Interactive Chatbot using Gemini API
Type 'quit', 'exit', or 'bye' to end the conversation
"""

from openai import OpenAI
import sys
import os
import re

# Read API key from .dev.vars file
def load_api_key():
    try:
        with open(".dev.vars", "r") as f:
            content = f.read()
            match = re.search(r'OPENAI_API_KEY=(.+)', content)
            if match:
                return match.group(1).strip()
    except FileNotFoundError:
        print("Error: .dev.vars file not found!")
        print("Please make sure the server is set up correctly.")
        sys.exit(1)
    return "sk-your-custom-key"

# Configure the client
client = OpenAI(
    base_url="http://127.0.0.1:8787/v1",
    api_key=load_api_key()
)

# Store conversation history
messages = []

print("=" * 60)
print(">> Gemini Chatbot - Powered by gemini-2.5-flash")
print("=" * 60)
print("Type your message and press Enter. Type 'quit' to exit.")
print("Type 'clear' to start a new conversation.")
print("Type 'switch-pro' to use the more powerful model.")
print("Type 'switch-flash' to use the faster model.")
print("=" * 60)
print()

current_model = "gemini-2.5-flash"

while True:
    # Get user input
    user_input = input("You: ").strip()

    if not user_input:
        continue

    # Check for exit commands
    if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
        print("\n>> Goodbye! Thanks for chatting!")
        break

    # Check for clear command
    if user_input.lower() == 'clear':
        messages = []
        print("\n>> Conversation cleared!\n")
        continue

    # Check for model switch
    if user_input.lower() == 'switch-pro':
        current_model = "gemini-2.5-pro"
        print(f"\n>> Switched to {current_model} (slower but smarter)\n")
        continue

    if user_input.lower() == 'switch-flash':
        current_model = "gemini-2.5-flash"
        print(f"\n>> Switched to {current_model} (faster)\n")
        continue

    # Add user message to conversation
    messages.append({"role": "user", "content": user_input})

    # Get response from Gemini
    try:
        print("Bot: ", end="", flush=True)

        # Stream the response for a better experience
        stream = client.chat.completions.create(
            model=current_model,
            messages=messages,
            stream=True
        )

        assistant_response = ""
        for chunk in stream:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end="", flush=True)
                assistant_response += content

        print("\n")

        # Add assistant response to conversation history
        messages.append({"role": "assistant", "content": assistant_response})

    except Exception as e:
        print(f"\n>> Error: {e}\n")
        # Remove the last user message since we got an error
        messages.pop()
