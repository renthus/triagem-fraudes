"""Cliente HTTP REST para comunicação com o LLM com tratamento de erros e logs seguros."""

import logging
import requests

from src.config import LLMConfig

logger = logging.getLogger(__name__)


class LLMClientError(Exception):
    """Erro base na comunicação com o serviço de LLM."""


class LLMAuthenticationError(LLMClientError):
    """Erro de autenticação (credencial inválida ou sem permissão)."""


class LLMUnavailableError(LLMClientError):
    """Serviço de LLM temporariamente indisponível."""


class LLMTimeoutError(LLMClientError):
    """Tempo limite excedido ao aguardar resposta do LLM."""


def send_chat_request(config: LLMConfig, system_prompt: str, user_prompt: str) -> str:
    """Envia requisição POST ao endpoint OpenAI-compatível e retorna o texto gerado."""
    headers = {"Content-Type": "application/json"}
    if config.api_key:
        headers["Authorization"] = f"Bearer {config.api_key}"

    payload = {
        "model": config.model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": config.temperature,
        "max_tokens": config.max_tokens,
    }

    logger.info(
        "Enviando solicitação ao LLM (modelo=%s, timeout=%ss, max_tokens=%s)",
        config.model,
        config.timeout,
        config.max_tokens,
    )

    try:
        response = requests.post(
            config.api_url,
            headers=headers,
            json=payload,
            timeout=config.timeout,
        )
    except requests.exceptions.Timeout as exc:
        logger.error("Timeout ao aguardar resposta do LLM após %ss.", config.timeout)
        raise LLMTimeoutError(
            f"Tempo limite excedido ({config.timeout}s) ao aguardar resposta do LLM."
        ) from exc
    except requests.exceptions.ConnectionError as exc:
        logger.error("Falha de conexão com o servidor de LLM.")
        raise LLMUnavailableError(
            "Falha de comunicação: não foi possível conectar ao servidor do LLM."
        ) from exc
    except requests.exceptions.RequestException as exc:
        logger.error("Erro HTTP na requisição ao LLM.")
        raise LLMClientError(f"Erro na requisição HTTP ao LLM: {exc}") from exc

    logger.info("Resposta recebida do LLM (HTTP %s).", response.status_code)

    if response.status_code in (401, 403):
        raise LLMAuthenticationError(
            f"Credencial inválida ou sem permissão (HTTP {response.status_code}). "
            "Verifique LLM_API_KEY no arquivo .env."
        )
    if response.status_code == 429:
        raise LLMUnavailableError(
            "Limite de requisições atingido no provedor de LLM (HTTP 429). "
            "Aguarde alguns instantes e tente novamente."
        )
    if response.status_code >= 500:
        raise LLMUnavailableError(
            f"Serviço de LLM temporariamente indisponível (HTTP {response.status_code})."
        )
    if response.status_code >= 400:
        raise LLMClientError(
            f"Erro na solicitação ao LLM (HTTP {response.status_code}). "
            "Verifique LLM_API_URL e LLM_MODEL no arquivo .env."
        )

    try:
        data = response.json()
        content = data["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise LLMClientError(
            "Resposta do servidor de LLM em formato JSON inesperado."
        ) from exc

    return (content or "").strip()
