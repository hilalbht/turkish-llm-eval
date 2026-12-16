"""Türkçe metin özetleyen küçük FastAPI servisi."""

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.llm import LLMError, OllamaClient
from app.prompts import PROMPT_VERSION, build_summary_prompt

app = FastAPI(title="Türkçe Özetleyici", version="0.1.0")


class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=50, max_length=10_000, description="Özetlenecek Türkçe metin")
    max_sentences: int = Field(3, ge=1, le=10, description="Özetteki en fazla cümle sayısı")


class SummarizeResponse(BaseModel):
    summary: str
    model: str
    prompt_version: str


def get_llm() -> OllamaClient:
    return OllamaClient()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/summarize", response_model=SummarizeResponse)
def summarize(req: SummarizeRequest, llm: OllamaClient = Depends(get_llm)):
    if not req.text.strip():
        raise HTTPException(status_code=422, detail="Metin boş olamaz")

    prompt = build_summary_prompt(req.text, req.max_sentences)
    try:
        summary = llm.generate(prompt)
    except LLMError:
        raise HTTPException(status_code=503, detail="Model servisine ulaşılamadı") from None

    if not summary:
        raise HTTPException(status_code=502, detail="Model boş cevap döndü")

    return SummarizeResponse(summary=summary, model=llm.model, prompt_version=PROMPT_VERSION)
