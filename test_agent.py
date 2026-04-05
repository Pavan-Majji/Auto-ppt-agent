import os
import sys

# Add path to import
sys.path.insert(0, os.path.abspath('.'))

from mcp_servers.image_server import generate_ai_image
from core.llm import LLMClient
from agent.prompts import CONTENT_ENRICHER_SYSTEM, enricher_user

# Test Image
print("Testing Image...")
result = generate_ai_image("A futuristic city", 512, 512)
if result.get("status") == "ok":
    print("IMAGE SUCCESS (First 100 chars):", result.get("data", "")[:100])
else:
    print("IMAGE ERROR:", result)

# Test LLM
print("\nTesting LLM...")
client = LLMClient()
resp = client.complete(CONTENT_ENRICHER_SYSTEM, enricher_user("Test Title", "Basic background info", "tech professionals"))
print("\n--- LLM RESPONSE ---")
print(resp)
print("--------------------")
print(f"Number of bullet points: {resp.count('•')}")
