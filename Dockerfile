FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATA_DIR=/app/kb \
    VECTOR_STORE=none \
    EMBEDDING_PROVIDER=hash \
    LLM_PROVIDER=groq \
    LLM_MODEL=openai/gpt-oss-20b \
    MIN_CONFIDENCE=0.38 \
    FRONTEND_DIR=/app/frontend

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY app /app/app
COPY frontend /app/frontend
COPY kb /app/kb
COPY run.py /app/run.py

# مستخدم غير جذر (مش مطلوب على Render لكنه أأمن)
RUN useradd -m -u 1000 user && chown -R user:user /app
USER user

EXPOSE 10000

CMD ["python", "run.py"]
