import os

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from main import (
    COMPOSITE_EMOTIONS,
    RULE_EVIDENCE,
    EvidenceResponse,
    analyze_emotion_with_gpt,
    find_neologisms,
    find_sentiment_words,
    sentiment_reference,
)

# 앱에서 보낸 요청만 받도록 하는 공유 토큰 (설정하지 않으면 검사하지 않음)
APP_TOKEN = os.environ.get("APP_TOKEN")

app = FastAPI()


class AnalyzeRequest(BaseModel):
    text: str


@app.post("/analyze")
def analyze(req: AnalyzeRequest, x_app_token: str | None = Header(default=None)):
    if APP_TOKEN and x_app_token != APP_TOKEN:
        raise HTTPException(status_code=401)
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="text가 비어 있습니다")

    # main()과 같은 방식(감성사전 근거단어 + 신조어 용례)으로 판독합니다.
    neologisms = find_neologisms(text)
    words = find_sentiment_words(text)
    reference = sentiment_reference(words) if words else ""
    analysis = analyze_emotion_with_gpt(text, neologisms, RULE_EVIDENCE, reference, EvidenceResponse)

    return {
        "primary": analysis.primary_emotion.value,
        "secondary": analysis.secondary_emotion.value,
        "composite": COMPOSITE_EMOTIONS.get(frozenset({analysis.primary_emotion, analysis.secondary_emotion})),
        "intensity": analysis.intensity,
        "confidence": analysis.confidence_score,
        "advice": analysis.advice,
        # 감성사전이 없으면 모델이 근거 단어를 지어낼 수 있어 비웁니다 (main()과 같음)
        "evidence_words": analysis.evidence_words if words else [],
        "neologisms": neologisms,
    }
