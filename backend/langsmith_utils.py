import os
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))


def is_langsmith_enabled() -> bool:
    return bool(os.getenv("LANGSMITH_API_KEY"))


def get_langsmith_config() -> Dict[str, Any]:
    return {
        "api_key": os.getenv("LANGSMITH_API_KEY"),
        "project": os.getenv("LANGSMITH_PROJECT", "mountain-safety-agent"),
        "tracing": os.getenv("LANGSMITH_TRACING", "true").lower() == "true",
        "endpoint": os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com"),
    }


def configure_langsmith_environment() -> Dict[str, Any]:
    config = get_langsmith_config()
    if config["api_key"]:
        os.environ.setdefault("LANGSMITH_API_KEY", config["api_key"])
        os.environ.setdefault("LANGSMITH_PROJECT", config["project"])
        os.environ.setdefault("LANGSMITH_TRACING", "true")
        os.environ.setdefault("LANGSMITH_ENDPOINT", config["endpoint"])
    return config
