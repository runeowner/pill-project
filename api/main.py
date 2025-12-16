from fastapi import FastAPI, UploadFile, File
from ultralytics import YOLO
import uvicorn
from PIL import Image
import io

app = FastAPI()

# 1️⃣ 모델 로드
model = YOLO("../runs/classify/train/weights/best.pt")

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # 2️⃣ 이미지 받기
    image_bytes = await file.read()
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    # 3️⃣ 모델 예측
    results = model(img)
    probs = results[0].probs  # class probabilities

    # 4️⃣ 가장 높은 확률의 class
    top1 = int(probs.top1)
    confidence = float(probs.top1conf)

    return {
        "class_id": top1,
        "confidence": confidence
    }


@app.get("/")
def root():
    return {"msg": "YOLO Pill Classification API Running!"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
