FROM python:3.11-slim

WORKDIR /srv
ENV PYTHONPATH=/srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Por defecto se levanta el dashboard; docker-compose cambia el comando
# para el simulador y el colector (misma imagen, distinto servicio).
EXPOSE 8501
CMD ["streamlit", "run", "app/dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]
