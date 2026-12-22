"""Orquestração do fluxo individual e em lote de triagem de mensagens suspeitas."""

from dataclasses import dataclass
import logging

from src.config import ConfigError, LLMConfig, load_config
from src.llm_client import LLMClientError, send_chat_request
from src.prompts import SYSTEM_PROMPT, build_user_prompt
from src.validator import (
    AnalysisResult,
    ResponseFormatError,
    ValidationError,
    parse_llm_response,
    validate_input,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class BatchItemResult:
    item_id: str
    canal: str
    sucesso: bool
    resultado: AnalysisResult | None = None
    erro: str | None = None


def triage_message(
    canal: str,
    mensagem: str,
    contexto: str = "",
    config: LLMConfig | None = None,
) -> AnalysisResult:
    """Valida a entrada, consulta o LLM e valida a resposta estruturada."""
    canal_ok, mensagem_ok, contexto_ok = validate_input(canal, mensagem, contexto)
    cfg = config if config is not None else load_config()
    logger.info("Iniciando triagem (canal=%s, tamanho=%d chars).", canal_ok, len(mensagem_ok))
    user_prompt = build_user_prompt(canal_ok, mensagem_ok, contexto_ok)
    raw_response = send_chat_request(cfg, SYSTEM_PROMPT, user_prompt)
    result = parse_llm_response(raw_response)
    logger.info(
        "Triagem concluída (canal=%s, classificacao=%s, risco=%s).",
        canal_ok,
        result.classificacao,
        result.nivel_risco,
    )
    return result


def triage_batch(
    items: list[dict],
    config: LLMConfig | None = None,
) -> list[BatchItemResult]:
    """Processa um lote de mensagens sem interromper a execução em caso de falha isolada."""
    cfg = config if config is not None else load_config()
    resultados: list[BatchItemResult] = []
    logger.info("Iniciando triagem em lote (%d itens).", len(items))

    for idx, item in enumerate(items, start=1):
        item_id = str(item.get("id", f"item-{idx}"))
        canal = str(item.get("canal", ""))
        mensagem = str(item.get("mensagem", ""))
        contexto = str(item.get("contexto", ""))

        try:
            res = triage_message(
                canal=canal,
                mensagem=mensagem,
                contexto=contexto,
                config=cfg,
            )
            resultados.append(
                BatchItemResult(
                    item_id=item_id,
                    canal=canal.strip().lower(),
                    sucesso=True,
                    resultado=res,
                )
            )
        except (ValidationError, ConfigError, LLMClientError, ResponseFormatError) as exc:
            logger.warning("Falha no item %s do lote: %s", item_id, exc)
            resultados.append(
                BatchItemResult(
                    item_id=item_id,
                    canal=canal.strip().lower() or "nao_informado",
                    sucesso=False,
                    erro=str(exc),
                )
            )

    logger.info("Triagem em lote finalizada (%d itens processados).", len(resultados))
    return resultados
