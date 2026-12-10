"""Orquestração do fluxo de triagem de mensagens suspeitas."""

from src.config import LLMConfig, load_config
from src.llm_client import send_chat_request
from src.prompts import SYSTEM_PROMPT, build_user_prompt
from src.validator import AnalysisResult, parse_llm_response, validate_input


def triage_message(
    canal: str,
    mensagem: str,
    contexto: str = "",
    config: LLMConfig | None = None,
) -> AnalysisResult:
    """Valida a entrada, consulta o LLM e valida a resposta estruturada."""
    canal_ok, mensagem_ok, contexto_ok = validate_input(canal, mensagem, contexto)
    cfg = config if config is not None else load_config()
    user_prompt = build_user_prompt(canal_ok, mensagem_ok, contexto_ok)
    raw_response = send_chat_request(cfg, SYSTEM_PROMPT, user_prompt)
    return parse_llm_response(raw_response)
