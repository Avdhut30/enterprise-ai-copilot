FROM python:3.11-slim

WORKDIR /app

# ✅ make pip more reliable on slow networks
ENV PIP_DEFAULT_TIMEOUT=120
ENV PIP_RETRIES=10

# (Optional but recommended for some wheels)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /app/requirements.txt

# ✅ IMPORTANT: use PyTorch repo as EXTRA index (not the only index)
RUN pip install --upgrade pip \
 && pip install --no-cache-dir \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    torch==2.4.1+cpu torchvision==0.19.1+cpu torchaudio==2.4.1+cpu \
 && pip install --no-cache-dir -r /app/requirements.txt

COPY . /app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
