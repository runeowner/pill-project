FROM python:3.10

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# requirements 먼저 복사
COPY requirements_docker.txt /app/

# numpy는 1.26.4 유지!
RUN pip install --no-cache-dir numpy==1.26.4

# 나머지 패키지 설치 (numpy 덮어쓰지 않도록)
RUN pip install --no-cache-dir -r requirements_docker.txt

RUN mkdir -p /app/uploads

COPY best.pt /app/best.pt
COPY pill_model.py /app/
COPY class_mapping.py /app/
COPY class_mapping.json /app/
COPY api_server.py /app/
COPY api /app/api

CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
