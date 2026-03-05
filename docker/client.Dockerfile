FROM python:3.10

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir -r client/requirements.txt

CMD ["streamlit", "run", "client/app.py", "--server.address=0.0.0.0"]