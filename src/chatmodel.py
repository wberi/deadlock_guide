import httpx

BASE_MODEL = "qwen3:14b"

#llm class
class ChatModel:
    def __init__(self, base_url="http://localhost:11434", key=None):
        self.chat_url = f"{base_url.rstrip('/').removesuffix('/v1')}/api/chat"
        self.client = httpx.Client(timeout=60.0)

    #make a call to the llm
    def call(self, model: str, messages: list[dict], temperature: float, max_tokens: int) -> str:
        payload = {
            "model": model,
            "messages": messages,
            "stream": False, #get answer in one piece
            "think": False, #disable thinking for faster answers
            "options": {
                "temperature": temperature, #set temperature to limit creativity
                "num_predict": max_tokens, #set max tokens to avoid overcomplication
            },
        }

        #send request, wait for error, than get answer
        resp = self.client.post(self.chat_url, json=payload)
        resp.raise_for_status()
        return resp.json()["message"]["content"].strip()
    
    #query call (low temp for more deterministic answers)
    def generate_query(self, messages: list[dict]) -> str:
        return self.call(BASE_MODEL, messages, temperature=0.1, max_tokens=512)
    
    #answer call (higher temp for more creative answers)
    def generate_answer(self, messages: list[dict]) -> str:
        return self.call(BASE_MODEL, messages, temperature=0.7, max_tokens=256)