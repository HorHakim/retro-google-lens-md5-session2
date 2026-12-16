# Rétro Google Lens

Prenez une photo : un modèle de vision (VLM, via Groq) la décrit, donne un score de confiance et un lien de recherche Google.
Back-end FastAPI, front HTML/CSS/JS vanilla servi par le même service.

## Lancer en local

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # puis renseigner GROQ_API_KEY
uvicorn app.main:app --reload
```

Ouvrir http://127.0.0.1:8000.

- `GET /health` → `{"status": "ok"}`
- `POST /api/analyze` (multipart, champ `image`) → `{"description", "confiance", "url"}`

```bash
curl -F image=@example.jpeg http://127.0.0.1:8000/api/analyze
```

## Déployer sur Railway

1. Pousser le dépôt sur GitHub.
2. Sur Railway : **New Project → Deploy from GitHub repo**, choisir le dépôt. `railway.json` et `Procfile` configurent le build (Nixpacks), le démarrage et le healthcheck.
3. Onglet **Variables** : ajouter `GROQ_API_KEY` (obligatoire) et, si besoin, `VLM_MODEL`, `VLM_TIMEOUT_SECONDS`, `MAX_UPLOAD_MB`, `MAX_IMAGE_SIDE`, `LOG_LEVEL`. `PORT` est fourni par Railway.
4. Onglet **Settings → Networking → Generate Domain** pour obtenir l'URL publique.

## Variables d'environnement

Voir `.env.example`.
