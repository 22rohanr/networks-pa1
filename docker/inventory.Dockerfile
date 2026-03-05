FROM python:3.10

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir -r inventory/requirements.txt

CMD ["python", "-m", "inventory.server"]