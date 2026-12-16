import base64
import json
import re
from pathlib import Path

from groq import Groq
from pydantic import BaseModel, ValidationError, field_validator

from app import config

PROMPT_PATH = Path(__file__).parent / "prompts" / "system_prompt.md"


class VlmError(Exception):
    """Échec de l'appel au VLM ou réponse inexploitable."""


class VlmResult(BaseModel):
    description: str
    confiance: float

    @field_validator("description")
    @classmethod
    def _non_vide(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("description vide")
        return v

    @field_validator("confiance")
    @classmethod
    def _borne(cls, v: float) -> float:
        return min(1.0, max(0.0, v))


class Agent:
    def __init__(self):
        if not config.GROQ_API_KEY:
            raise VlmError("Clé API du VLM non configurée.")
        self.client = Groq(api_key=config.GROQ_API_KEY, timeout=config.VLM_TIMEOUT_SECONDS, max_retries=0)

    @staticmethod
    def encode_image(image_bytes: bytes) -> str:
        return base64.b64encode(image_bytes).decode("utf-8")

    @staticmethod
    def read_file(file_path: Path) -> str:
        return file_path.read_text(encoding="utf-8")


def parse_vlm_response(raw: str) -> VlmResult:
    text = (raw or "").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.IGNORECASE).strip()
    try:
        return VlmResult.model_validate(json.loads(text))
    except (json.JSONDecodeError, ValidationError, TypeError):
        raise VlmError("Réponse du VLM inexploitable.") from None


class GoogleLensAgent(Agent):
    def ask_vlm(self, image_bytes: bytes) -> VlmResult:
        base64_image = Agent.encode_image(image_bytes)
        try:
            completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": Agent.read_file(PROMPT_PATH)},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"},
                            },
                        ],
                    }
                ],
                model=config.VLM_MODEL,
                response_format={"type": "json_object"},
                temperature=0,
            )
            content = completion.choices[0].message.content
        except Exception as exc:  # timeout, réseau, quota... : jamais de détail au client
            raise VlmError(f"Appel au VLM échoué ({type(exc).__name__}).") from None
        return parse_vlm_response(content)
