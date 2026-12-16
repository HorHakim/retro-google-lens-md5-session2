import os

from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
VLM_MODEL = os.environ.get("VLM_MODEL", "qwen/qwen3.8-27b")
VLM_TIMEOUT_SECONDS = float(os.environ.get("VLM_TIMEOUT_SECONDS", "30"))
MAX_UPLOAD_BYTES = int(float(os.environ.get("MAX_UPLOAD_MB", "10")) * 1024 * 1024)
MAX_IMAGE_SIDE = int(os.environ.get("MAX_IMAGE_SIDE", "1568"))
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
