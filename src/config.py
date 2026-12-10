"""Carregamento e validação de configurações da aplicação."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv


class ConfigError(Exception):
    """Erro de configuração ausente ou inválida."""


@dataclass(frozen=True)
class LLMConfig:
    api_url: str
    api_key: str
    model: str
    timeout: int


def load_config(require_api_key: bool = True) -> LLMConfig:
    """Carrega e valida as variáveis de ambiente necessárias para chamar o LLM."""
    load_dotenv()

    api_url = os.getenv("LLM_API_URL", "").strip()
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()
    timeout_raw = os.getenv("LLM_TIMEOUT", "30").strip()

    if not api_url:
        raise ConfigError(
            "Configuração ausente: defina LLM_API_URL no arquivo .env (veja .env.example)."
        )
    if not api_url.startswith(("http://", "https://")):
        raise ConfigError(
            "Configuração inválida: LLM_API_URL deve começar com http:// ou https://."
        )
    if not model:
        raise ConfigError(
            "Configuração ausente: defina LLM_MODEL no arquivo .env (veja .env.example)."
        )
    if require_api_key and not api_key:
        raise ConfigError(
            "Credencial ausente: defina LLM_API_KEY no arquivo .env (nunca versione sua chave)."
        )

    try:
        timeout = int(timeout_raw)
        if timeout <= 0:
            raise ValueError
    except ValueError as exc:
        raise ConfigError(
            "Configuração inválida: LLM_TIMEOUT deve ser um número inteiro positivo."
        ) from exc

    return LLMConfig(
        api_url=api_url,
        api_key=api_key,
        model=model,
        timeout=timeout,
    )
