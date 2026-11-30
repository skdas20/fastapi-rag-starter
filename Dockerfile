FROM python:3.13-slim
WORKDIR /app
COPY pyproject.toml LICENSE ./
COPY rag_starter/ ./rag_starter/
RUN pip install --no-cache-dir .
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "rag_starter.main:app", "--host", "0.0.0.0", "--port", "8000"]
