import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(
    base_url=os.getenv("ANTHROPIC_BASE_URL"),
    auth_token=os.getenv("ANTHROPIC_AUTH_TOKEN"),
)

print("Testing Fuel iX connection...")

message = client.messages.create(
    model=os.getenv("ANTHROPIC_MODEL"),
    max_tokens=50,
    messages=[
        {"role": "user", "content": "Say hello in one word."}
    ]
)

print("✅ Response:", message.content[0].text)