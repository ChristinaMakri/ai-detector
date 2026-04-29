from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from analyzer import analyze

app = FastAPI(title="AI Text Detector")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["POST"],
    allow_headers=["*"],
)


class TextInput(BaseModel):
    text: str


@app.post("/analyze")
async def analyze_text(body: TextInput):
    if len(body.text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Text must be at least 50 characters.")
    if len(body.text) > 5000:
        raise HTTPException(status_code=400, detail="Text must be under 5000 characters.")
    return analyze(body.text)
