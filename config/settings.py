"""
Centralized configuration for Autonomous AI Companies platform.
Loads from .env file with sensible defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from config directory
ENV_PATH = Path(__file__).parent / ".env"
if ENV_PATH.exists():
    load_dotenv(ENV_PATH)
else:
    # Try project root
    ROOT_ENV = Path(__file__).parent.parent / ".env"
    if ROOT_ENV.exists():
        load_dotenv(ROOT_ENV)


class LLMConfig:
    """LLM provider configuration."""
    PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
    
    # Ollama (local)
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "deepseek-r1:7b")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    # OpenAI (cloud)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    
    # Anthropic (cloud)
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-3-haiku-20240307")


class ServerConfig:
    """API server configuration."""
    HOST = os.getenv("API_HOST", "0.0.0.0")
    PORT = int(os.getenv("API_PORT", "8000"))


class StorageConfig:
    """Storage and database configuration."""
    CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR", "./data/chromadb")
    COMPANIES_DATA_DIR = os.getenv("COMPANIES_DATA_DIR", "./data/companies")
    

class AgentConfig:
    """Default agent behavior configuration."""
    MAX_THINKING_TIME = 120  # seconds
    MAX_RETRIES = 3
    TASK_TIMEOUT = 300  # seconds
    
    # Agent-specific creativity settings (temperature)
    TEMPERATURES = {
        "ceo": 0.7,
        "marketing": 0.8,      # More creative
        "sales": 0.6,
        "operations": 0.3,     # More precise
        "finance": 0.2,        # Most precise
    }


class AppConfig:
    """Master config aggregator."""
    llm = LLMConfig()
    server = ServerConfig()
    storage = StorageConfig()
    agents = AgentConfig()
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    
    PROJECT_ROOT = Path(__file__).parent.parent
    VERSION = "1.0.0"
    APP_NAME = "Autonomous AI Companies"


# Singleton
settings = AppConfig()
