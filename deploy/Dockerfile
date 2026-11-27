# Hugging Face Space (Docker SDK). Built from the folder made by deploy/build_space.py.

# ---- 1. build the React app ----
FROM node:22-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# ---- 2. Python runtime (CPU) ----
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 user
WORKDIR /home/user/app
COPY requirements-deploy.txt .
RUN pip install --no-cache-dir torch==2.11.0 torchvision==0.26.0 --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r requirements-deploy.txt \n && pip uninstall -y opencv-python opencv-python-headless && pip install --no-cache-dir 'opencv-python-headless<5'
COPY --chown=user . .
COPY --from=web --chown=user /web/dist ./deploy/frontend_dist
USER user
ENV HOME=/home/user PYTHONUNBUFFERED=1 YOLO_CONFIG_DIR=/tmp/ultralytics
EXPOSE 7860
CMD ["uvicorn", "deploy.hf_app:app", "--host", "0.0.0.0", "--port", "7860"]
