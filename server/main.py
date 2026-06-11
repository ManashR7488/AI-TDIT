from fastapi import FastAPI
from app.agent.tools.date_tools import get_current_context
from app.agent.prompts.prompts import build_system_prompt



app = FastAPI()

@app.get("/")
def read_root():
    context = get_current_context()
    ctx = build_system_prompt()
    return {"Hello": "World", "Context": context, "system_context": ctx}

