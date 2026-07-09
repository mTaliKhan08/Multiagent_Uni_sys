import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Config:
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "groq/llama3-8b-8192")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.0"))
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", "10"))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))
    DB_PATH: str = os.getenv("DB_PATH", "sqlite:///data/logs/audit.db")
    CHROMA_DB_DIR: str = os.getenv("CHROMA_DB_DIR", "./data/chroma_db")

    # LoRA Orchestrator (local fine-tuned model)
    LOCAL_ORCHESTRATOR_MODEL: str = os.getenv("LOCAL_ORCHESTRATOR_MODEL", "Qwen/Qwen1.5-1.8B")
    LOCAL_ORCHESTRATOR_ADAPTER: str = os.getenv("LOCAL_ORCHESTRATOR_ADAPTER", "models/adapters/phase3_final_lora")

config = Config()
