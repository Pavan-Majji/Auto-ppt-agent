import os
import sys

sys.path.insert(0, os.path.abspath('.'))
from mcp_servers.image_server import generate_ai_image

try:
    res = generate_ai_image("a cyberpunk city", 512, 512)
    print("RES STATUS:", res.get("status"))
    print("RES SOURCE:", res.get("source"))
    print("RES DATA START:", res.get("data", "")[:50])
except Exception as e:
    print("EX:", type(e), e)
