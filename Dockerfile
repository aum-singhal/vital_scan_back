FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python -c "from models.risk_model import train_risk_model; train_risk_model(); from models.pattern_model import train_pattern_model; train_pattern_model()"

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
