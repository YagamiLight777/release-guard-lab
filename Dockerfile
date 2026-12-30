FROM python:3.12-slim
WORKDIR /app
COPY service.py gate.py ./
USER 10001
EXPOSE 8080
CMD ["python", "service.py"]
