FROM python:3.14-slim

WORKDIR /app

COPY app/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./

ENV FLASK_DEBUG=false
EXPOSE 5000

CMD ["python", "app.py"]
