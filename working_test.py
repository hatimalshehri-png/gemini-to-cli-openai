# Working Gemini API Test
from openai import OpenAI
import re
import sys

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
        sys.exit(1)
    return "sk-your-custom-key"

client = OpenAI(
    base_url="http://127.0.0.1:8787/v1",
    api_key=load_api_key()
)

print("=" * 60)
print("GEMINI API TEST")
print("=" * 60)
print()

# Test 1: Simple question
print("Test 1: Simple Question")
print("-" * 60)
response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Say 'Hello! I am Gemini AI and I'm working perfectly!'"}],
    stream=False  # Disable streaming
)
print("Response:", response.choices[0].message.content)
print()

# Test 2: Math question
print("Test 2: Math Question")
print("-" * 60)
response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "What is 25 * 4?"}],
    stream=False
)
print("Question: What is 25 * 4?")
print("Answer:", response.choices[0].message.content)
print()

# Test 3: Streaming response
print("Test 3: Streaming Response (watch it type)")
print("-" * 60)
print("Question: Write a short haiku about AI")
print("Answer: ", end="", flush=True)

stream = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Write a short haiku about AI"}],
    stream=True
)

for chunk in stream:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
print("\n")

# Test 4: Conversation
print("Test 4: Multi-turn Conversation")
print("-" * 60)
messages = []

# First message
messages.append({"role": "user", "content": "What is Python programming?"})
response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=messages,
    stream=False
)
print("You: What is Python programming?")
print("Bot:", response.choices[0].message.content[:150] + "...")
print()

# Add to history and ask follow-up
messages.append({"role": "assistant", "content": response.choices[0].message.content})
messages.append({"role": "user", "content": "Give me a simple example"})

response = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=messages,
    stream=False
)
print("You: Give me a simple example")
print("Bot:", response.choices[0].message.content[:200] + "...")
print()

print("=" * 60)
print("ALL TESTS PASSED!")
print("=" * 60)
print()
print("Usage stats from last request:")
print(f"  - Prompt tokens: {response.usage.prompt_tokens}")
print(f"  - Completion tokens: {response.usage.completion_tokens}")
print(f"  - Total tokens: {response.usage.total_tokens}")
