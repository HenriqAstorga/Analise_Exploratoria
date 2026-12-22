import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


PROJECT_DIR = Path(__file__).resolve().parent


def list_models():
    """Retorna os modelos Gemini disponíveis para geração de texto, filtrando modelos Gemma e não textuais."""
    # Carrega o .env a partir de PROJECT_DIR para funcionar independente da pasta de execução
    load_dotenv(PROJECT_DIR / ".env")
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "Nenhuma chave de API encontrada no .env (GEMINI_API_KEY ou GOOGLE_API_KEY)."
        )

    client = genai.Client(api_key=api_key)

    # Ignora modelos Gemma e Gemini 2
    
    # porque falham ou não são adequados para gerar relatórios executivos em texto
    ignored_terms = ("gemma","image","banana","lyria","embedding","deep-research","antigravity","gemini-2","gemini-omni")

    models: list= []
    for model in client.models.list():
        name = model.name.removeprefix("models/")
        if "generateContent" in (model.supported_actions or []):
            if not any(term in name for term in ignored_terms):
                models.append(name)

    return models


