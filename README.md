# Meme Generator (Flask + Pillow + Docker)

Web aplikacija za pravljenje mema. Učitaš sliku, upišeš gornji i donji tekst, a aplikacija
generiše meme (bijeli tekst sa crnim rubom, klasičan format) i prikaže ga u browseru.

Projekat je napravljen za vježbu **dockerizacije** – aplikacija se pokreće u Docker kontejneru.

## Tehnologije

| Šta | Čime |
|---|---|
| Jezik | Python 3.12 |
| Web framework | Flask |
| Obrada slika | Pillow |
| Kontejner | Docker (`python:3.12-slim`) + docker-compose |
| CI (bonus) | GitHub Actions (provjera da se projekat builda) |

## Kako radi

1. Korisnik u HTML formi bira sliku i upisuje gornji/donji tekst
2. Flask primi fajl (`POST /generate`)
3. Pillow otvori sliku, nacrta tekst i napravi novi PNG
4. Gotov meme se vraća u browser (base64, ništa se ne snima na disk)

## Pokretanje (Docker)

Potreban je samo [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
# 1) build image-a
docker build -t meme-generator .

# 2) pokretanje kontejnera
docker run -p 5000:5000 meme-generator
```

Otvori **http://localhost:5000** u browseru.

Provjera da kontejner radi (u drugom terminalu):

```bash
docker ps
```

Zaustavljanje: `Ctrl + C` u terminalu gdje je pokrenut kontejner.

### Docker Compose (alternativa)

```bash
docker compose up --build     # pokretanje
docker compose down           # gašenje i brisanje kontejnera
```

## Pokretanje bez Dockera (opcionalno, za razvoj)

```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```

## Struktura projekta

```
.
├── app.py                 # Flask aplikacija + obrada slike (Pillow)
├── templates/index.html   # HTML forma i prikaz mema
├── static/style.css       # stil
├── fonts/Anton-Regular.ttf  # font za meme (OFL licenca)
├── requirements.txt       # Python zavisnosti
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
└── .github/workflows/docker-build.yml   # GitHub Actions
```

## Napomene

- Podržani formati: PNG, JPG, GIF, WEBP, BMP (max 10 MB)
- Port se može promijeniti varijablom okruženja `PORT` (default 5000)
- Font Anton je pod SIL Open Font License (vidi `fonts/OFL.txt`)
