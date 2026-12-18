"""FastAPI backend. Run:  uvicorn app.api:app --reload
Then open http://127.0.0.1:8000 to see the demo store page with the chat widget."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .bot import SupportBot
from .config import BASE_DIR

app = FastAPI(title="E-commerce Support Chatbot")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
bot = SupportBot()


class ChatIn(BaseModel):
    message: str
    history: list[dict] = []


@app.post("/chat")
def chat(body: ChatIn):
    r = bot.chat(body.message, body.history)
    return {"answer": r.answer, "intent": r.intent, "sources": r.sources, "handoff": r.handoff}


@app.get("/health")
def health():
    return {"status": "ok", "llm": bot.llm is not None, "chunks": len(bot.retriever.chunks)}


app.mount("/widget", StaticFiles(directory=BASE_DIR / "widget"), name="widget")


@app.get("/")
def demo_page():
    return FileResponse(BASE_DIR / "widget" / "demo.html")
