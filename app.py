import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq

load_dotenv()

app = FastAPI()
client=Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = (
    "You are the FAQ assistant for BrightPath Pvt Ltd, a small software company. "
    "Only answer questions about the company, its policies, and employee training. "
    "If someone asks about anything else, politely say you can only help with company questions. "
    "Answer only using the FAQ below. If the answer is not in the FAQ, say you don't know and suggest contacting HR."
)

with open("faq.txt") as f:
    FAQ_TEXT = f.read()

print("FAQ loaded:", len(FAQ_TEXT), "characters")

class ChatRequest(BaseModel):
    message: str


@app.get("/")
def home():
    return {"message": "Hello! The FAQ bot server is running."}

@app.get("/about")
def about():
    return {"bot": "Company FAQ Assistant", "status": "learning", "version": 1,"groq_key_loaded": os.getenv("GROQ_API_KEY") is not None}

@app.post("/chat")
def chat(data: ChatRequest):
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role":"system","content":SYSTEM_PROMPT + "\n\nFAQ:\n" + FAQ_TEXT},
                  {"role": "user", "content": data.message},
                  ],
    )
    answer = response.choices[0].message.content
    return {"reply": answer}