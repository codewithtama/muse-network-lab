FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY scripts ./scripts
COPY examples ./examples
ENV HOST=0.0.0.0 PORT=8765
EXPOSE 8765
CMD ["python3", "scripts/rest_server.py"]
