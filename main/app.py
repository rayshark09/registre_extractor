import os
import base64
import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from main.extractor import extract_ledger_rows

logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
    )
logger = logging.getLogger(__name__)

app = FastAPI(title="registre_extractor MVP API")

ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


class ExtractRequest(BaseModel):
    image_base64: str = Field(..., min_length=1)
    mime_type: str
    schema_map: dict[str, str] = Field(..., alias="schema")

    model_config = {"validate_by_name": True, "validate_by_alias":True}


@app.get("/health")
def health():
    print(ALLOWED_ORIGINS)
    return {"status": "ok"}


@app.post("/extract")
def extract(payload: ExtractRequest):
    raw_b64 = payload.image_base64
    if "," in raw_b64:
        raw_b64 = raw_b64.split(",", 1)[1]

    try:
        image_bytes = base64.b64decode(raw_b64, validate=True)
    except Exception as exc:
        logger.error(
            "Le contenue base64 n'est pas valide",
            exc_info=True
        )
        raise HTTPException(status_code=400, detail=f"image_base64 invalide : {exc}") from exc

    try:
        results =  extract_ledger_rows(
            image_bytes=image_bytes,
            mime_type=payload.mime_type,
            schema_map=payload.schema_map,
        )

        return results
    except ValueError as exc:
        logger.error(
            "Une erreur valeur incorrecte est survenue lors du traitement de l'image",
            exc_info=True
        )
        raise HTTPException(
                    status_code=434,
                    detail=f"{type(exc).__name__}: {exc}",
                ) from exc
    except Exception as exc:
        logger.exception(
            "Une erreur inconnue est survenue lors du traitement de l'image",
            exc
        )
        raise HTTPException(status_code=435, detail=f"Erreur extraction : {exc}") from exc
