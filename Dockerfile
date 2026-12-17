FROM python:3.11-slim

# Logs immédiats dans la console (visibles dans CloudWatch) et pas de .pyc inutiles
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# 1) Dépendances d'abord : cette couche est mise en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install -r requirements.txt

# 2) Code de l'application 
COPY app.py agent.py tools.py ./
COPY vues ./vues
COPY data ./data

# 3) Exécution avec un utilisateur non-root
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8501

# Utilisé par Docker ; sur AWS, configurer aussi le health check de la cible sur /_stcore/health
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8501/_stcore/health').status == 200 else 1)"

# GEMINI_API_KEY n'est PAS dans l'image : elle est fournie au lancement (variable d'environnement / secret AWS)
CMD ["streamlit", "run", "app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true", \
     "--browser.gatherUsageStats=false"]
