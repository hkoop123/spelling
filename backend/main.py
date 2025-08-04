from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from openai import OpenAI
import json
import re

# FastAPI 앱 생성
app = FastAPI()

# CORS 설정 (React와 연결 허용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# OpenAI 클라이언트 생성 (자신의 키로 교체)
client = OpenAI(
    api_key=""
)

# 요청 모델
class Message(BaseModel):
    message: str

# 응답 모델
class Correction(BaseModel):
    start: int
    end: int
    suggestion: str

class CorrectionResponse(BaseModel):
    corrections: List[Correction]

# 문장 분리 함수 (한글+영문 지원)
def split_sentences(text: str) -> List[str]:
    return re.split(r'(?<=[.!?])\s+|(?<=[가-힣])\s+(?=[가-힣])', text)

# 교정 API 엔드포인트
@app.post("/spellcheck", response_model=CorrectionResponse)
async def spell_check(data: Message):
    sentences = split_sentences(data.message)
    all_corrections = []
    offset = 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            offset += 1  # 공백 포함
            continue

        prompt = f"""
다음 문장에서 맞춤법이 틀린 단어를 찾아주세요.
시작 인덱스(start), 끝 인덱스(end), 수정 제안(suggestion)을 포함해 JSON 형식으로 출력하세요.

문장: "{sentence}"

예시 형식:
{{
  "corrections": [
    {{
      "start": 0,
      "end": 2,
      "suggestion": "학교"
    }}
  ]
}}
"""

        try:
            completion = client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=512
            )
            raw = completion.choices[0].message.content
            print("✅ GPT 응답:", raw)
            parsed = json.loads(raw)

            # 위치 조정
            for correction in parsed.get("corrections", []):
                adjusted = {
                    "start": correction["start"] + offset,
                    "end": correction["end"] + offset,
                    "suggestion": correction["suggestion"]
                }
                all_corrections.append(adjusted)

        except Exception as e:
            print("❌ 오류 발생:", e)

        offset += len(sentence) + 1  # 문장 끝 + 공백 고려

    return {"corrections": all_corrections}

