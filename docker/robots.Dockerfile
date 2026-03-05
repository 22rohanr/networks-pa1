FROM python:3.10

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir -r robots/requirements.txt

CMD ["python", "-m", "robots.robot"]