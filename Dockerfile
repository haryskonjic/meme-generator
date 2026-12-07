# 1) Uradna osnovna slika (Python 3.12; "slim" = manjša različica)
FROM python:3.12-slim

# 2) Okoljske spremenljivke: vrata aplikacije + izpis Pythona brez medpomnjenja
ENV PORT=5000 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# 3) Delovni imenik v kontejnerju
WORKDIR /app

# 4) Rezervna pisava za Pillow (glavna pisava Anton je že v mapi fonts/)
RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

# 5) Najprej samo requirements.txt -> Docker ga shrani v predpomnilnik, ponovna gradnja je hitrejša
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6) Skopiraj preostalo kodo aplikacije v kontejner
COPY . .

# 7) Vrata, na katerih posluša Flask
EXPOSE 5000

# 8) Healthcheck -> v "docker ps" se vidi (healthy)
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# 9) Zagon aplikacije
CMD ["python", "app.py"]
