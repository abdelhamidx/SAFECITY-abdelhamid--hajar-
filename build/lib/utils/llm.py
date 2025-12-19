import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

def llm_chat(messages, model: str) -> str:
    """
    messages = [{"role":"system"|"user"|"assistant", "content": "..."}]
    """
    resp = completion(
        model=model,
        messages=messages,
        temperature=0.3,
    )
    return resp.choices[0].message["content"]

def default_models():
    fast = os.getenv("MODEL_FAST", "gpt-4o-mini")
    smart = os.getenv("MODEL_SMART", "gpt-4.1")
    return fast, smart
