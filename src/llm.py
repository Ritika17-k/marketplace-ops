import json
import re
import urllib.request

URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:8b"

def ask(system, user):
    body = {"model": MODEL, "stream": False, "think": False,
            "options": {"temperature": 0},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}]}
    request = urllib.request.Request(
        URL, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        text = json.load(response)["message"]["content"]
    return re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()

if __name__ == "__main__":
    print(ask("Answer in one short sentence.", "What does a late delivery mean?"))