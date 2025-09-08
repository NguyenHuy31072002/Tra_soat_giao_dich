# 1. Chọn base image Python
FROM python:3.11-slim

# 2. Thiết lập working directory trong container
WORKDIR /app

# 3. Copy file requirements và cài đặt dependencies
COPY setup.txt .
RUN pip install --no-cache-dir -r setup.txt

# 4. Copy toàn bộ source code vào container
COPY ./app ./app

# 5. Expose port cho FastAPI
EXPOSE 8000

# 6. Command chạy FastAPI
CMD ["uvicorn", "app.app:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
