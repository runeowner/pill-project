# api_server.py
import os
import json
import google.generativeai as genai
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import requests
from pill_model import PillClassifier
from class_mapping import CLASS_MAPPING
from pydantic import BaseModel


load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
EYAK_API_KEY = os.getenv("EYAK_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

try:
    gemini_model = genai.GenerativeModel("gemini-2.5-flash")
except:
    gemini_model = None


CLASS_MAPPING = {str(k): v for k, v in CLASS_MAPPING.items()}

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


classifier = PillClassifier()

UPLOAD_DIR = "/app/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class PillResponse(BaseModel):
    predicted_code: str
    confidence: float
    pill_info: Optional[dict] = None
    explanation: Optional[str] = None



from urllib.parse import urlencode, quote

def call_eyak_api(itemSeq: str):
    API_KEY = os.getenv("EYAK_API_KEY")
    if not API_KEY:
        print("⚠ EYAK_API_KEY 없음")
        return None

    encoded_key = quote(API_KEY, safe="")

    base_url = "https://apis.data.go.kr/1471000/DrbEasyDrugInfoService/getDrbEasyDrugList"

    params = {
        "serviceKey": encoded_key,
        "itemSeq": itemSeq,
        "type": "json"
    }

    try:
        url = f"{base_url}?{urlencode(params)}"
        print(" 요청 URL:", url)

        res = requests.get(url, timeout=5)

        print(" Raw API Response:", res.text[:300])

        data = res.json()
        items = data.get("body", {}).get("items")

        if not items:
            print(" 약 데이터 없음")
            return None

        item = items[0]

        return {
            "itemSeq": item.get("itemSeq"),
            "itemName": item.get("itemName"),
            "entpName": item.get("entpName"),
            "efcyQesitm": item.get("efcyQesitm"),
            "useMethodQesitm": item.get("useMethodQesitm"),
            "atpnQesitm": item.get("atpnQesitm"),
            "intrcQesitm": item.get("intrcQesitm"),
            "seQesitm": item.get("seQesitm"),
            "depositMethodQesitm": item.get("depositMethodQesitm"),
            "drugImage": item.get("drugImage") or item.get("itemImage"),
        }

    except Exception as e:
        print(" e약 API ERROR:", e)
        return None

# -----------------------------
# 5) LLM 설명 생성
# -----------------------------
def build_llm_explanation(pill_info: dict):
    if gemini_model is None:
        print("[DEBUG] gemini_model is NONE")
        return None

    prompt = f"""
너는 환자에게 약을 쉽게 설명하는 약사야.
아래 약 정보를 보고 핵심만 짧고 쉽게 요약해줘.
마지막 문장에 '정확한 복약 상담은 약사에게 문의하세요.'를 포함해줘.

- 제품명: {pill_info.get('itemName')}
- 효능: {pill_info.get('efcyQesitm')}
- 복용 방법: {pill_info.get('useMethodQesitm')}
- 주의사항: {pill_info.get('atpnQesitm')}
- 부작용: {pill_info.get('seQesitm')}
"""

    try:
        res = gemini_model.generate_content(prompt)
        print("[DEBUG] LLM RAW:", res)

        
        if hasattr(res, "text") and res.text:
            print("[DEBUG] USING res.text:", repr(res.text[:80]))
            return res.text

        if hasattr(res, "candidates") and res.candidates:
            parts = res.candidates[0].content.parts
            text_chunks = []

            for part in parts:
                if hasattr(part, "text") and part.text:
                    text_chunks.append(part.text)

            final_text = "\n".join(text_chunks).strip()
            if final_text:
                print("[DEBUG] USING candidates:", repr(final_text[:80]))
                return final_text

        print("[DEBUG] NO TEXT FOUND IN LLM RESPONSE")
        return None

    except Exception as e:
        print("[DEBUG] LLM ERROR:", e)
        return None




@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        temp_path = f"/app/uploads/{file.filename}"
        with open(temp_path, "wb") as f:
            f.write(contents)

        predicted_code, confidence = classifier.predict(temp_path)

        pill_info = None
        explanation = None

        mapping = CLASS_MAPPING.get(str(predicted_code))

        if mapping:
            itemSeq = mapping.get("itemSeq")
            pillName = mapping.get("name")

            pill_info = call_eyak_api(itemSeq)

            if not pill_info:
                pill_info = {
                    "itemSeq": itemSeq,
                    "itemName": pillName,
                    "drugImage": None
                }

            explanation = build_llm_explanation(pill_info)

        return {
            "predicted_code": predicted_code,
            "confidence": round(confidence, 4),
            "pill_info": pill_info,
            "explanation": explanation,
        }

    except Exception as e:
        return {"error": str(e)}
