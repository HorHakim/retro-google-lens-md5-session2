import asyncio
import logging
import time
from pathlib import Path

from fastapi import FastAPI, File, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import config
from app.images import InvalidImageError, prepare_image
from app.search import build_search_url
from app.vlm import GoogleLensAgent, VlmError

logging.basicConfig(level=config.LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("app")

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="Retro Google Lens", docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze(image: UploadFile = File(...)):
    start = time.perf_counter()
    status = 200
    try:
        data = await image.read(config.MAX_UPLOAD_BYTES + 1)
        prepared = await asyncio.to_thread(prepare_image, data)
        result = await asyncio.to_thread(lambda: GoogleLensAgent().ask_vlm(prepared))
        return {
            "description": result.description,
            "confiance": result.confiance,
            "url": build_search_url(result.description),
        }
    except InvalidImageError as exc:
        status = 400
        return JSONResponse({"detail": str(exc)}, status_code=400)
    except VlmError as exc:
        status = 502
        logger.warning("Erreur VLM: %s", exc)
        return JSONResponse(
            {"detail": "L'analyse de l'image a échoué. Veuillez réessayer dans un instant."},
            status_code=502,
        )
    except Exception:
        status = 500
        logger.exception("Erreur inattendue")
        return JSONResponse({"detail": "Une erreur interne est survenue."}, status_code=500)
    finally:
        logger.info("POST /api/analyze status=%s duree=%.2fs", status, time.perf_counter() - start)


@app.exception_handler(RequestValidationError)
async def invalid_request(_: Request, exc: RequestValidationError):
    return JSONResponse({"detail": "Aucune image reçue. Envoyez une image dans le champ « image »."}, status_code=400)


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    logger.exception("Erreur non gérée")
    return JSONResponse({"detail": "Une erreur interne est survenue."}, status_code=500)


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
