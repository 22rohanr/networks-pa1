FROM python:3.10

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir -r analytics/requirements.txt

CMD ["python", "-m", "analytics.server"]