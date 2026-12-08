import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
# Environment variables injected by Docker/Kubernetes take precedence.
load_dotenv(ROOT / '.env', override=False)
load_dotenv(ROOT / '.postgres.env', override=False)


def required(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f'Missing configuration: {name}')
    return value
