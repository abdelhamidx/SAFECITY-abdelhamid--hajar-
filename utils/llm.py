import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

def default_models():
    fast = os.getenv("MODEL_FAST")
    smart = os.getenv("MODEL_SMART")
    return fast, smart

def llm_chat(messages, model: str) -> str:
    """
    messages = [{"role": "...", "content": "..."}]
    model ex: gemini/gemini-2.5-flash-lite
    """
    resp = completion(
        model=model,
        messages=messages,
        temperature=0.3,
    )
    return resp.choices[0].message["content"]
