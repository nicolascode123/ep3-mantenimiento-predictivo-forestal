FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY api.py modelo.py servir.py mensajeria.py modelo.joblib dashboard.html ./
RUN useradd --uid 10001 --no-create-home forestal && install -d -o forestal /data
USER 10001
EXPOSE 8080
ENTRYPOINT ["sh","-c","if [ \"$1\" = serve ]; then exec python -m uvicorn servir:app --host 0.0.0.0 --port 8080; else exec \"$@\"; fi","entry"]
CMD ["python","-m","uvicorn","api:app","--host","0.0.0.0","--port","8000"]
