"""Testes do Marco 3 (Avançado): parametrização externa, lote resiliente e relatório Markdown."""

from unittest.mock import patch
import pytest

from src.analyzer import triage_batch
from src.config import ConfigError, LLMConfig, load_config
from src.llm_client import LLMUnavailableError
from src.reporter import generate_batch_markdown

FAKE_CFG = LLMConfig(
    api_url="https://api.exemplo.invalid/v1/chat/completions",
    api_key="chave-ficticia",
    model="modelo-teste",
    timeout=10,
    temperature=0.3,
    max_tokens=400,
    log_level="WARNING",
)


def test_load_config_parametros_avancados(monkeypatch):
    monkeypatch.setattr("src.config.load_dotenv", lambda: None)
    monkeypatch.setenv("LLM_API_URL", "https://api.exemplo.invalid/v1/chat/completions")
    monkeypatch.setenv("LLM_API_KEY", "chave-ficticia")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.setenv("LLM_TIMEOUT", "45")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.5")
    monkeypatch.setenv("LLM_MAX_TOKENS", "700")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    cfg = load_config()
    assert cfg.timeout == 45
    assert cfg.temperature == 0.5
    assert cfg.max_tokens == 700
    assert cfg.log_level == "DEBUG"


def test_load_config_temperature_invalida(monkeypatch):
    monkeypatch.setattr("src.config.load_dotenv", lambda: None)
    monkeypatch.setenv("LLM_API_URL", "https://api.exemplo.invalid/v1/chat/completions")
    monkeypatch.setenv("LLM_API_KEY", "chave-ficticia")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.setenv("LLM_TEMPERATURE", "3.5")

    with pytest.raises(ConfigError, match="LLM_TEMPERATURE"):
        load_config()


@patch("src.analyzer.send_chat_request")
def test_triage_batch_resiliente_a_falha_isolada(mock_send):
    mock_send.side_effect = [
        """CLASSIFICACAO: PROVAVEL_FRAUDE
NIVEL_RISCO: ALTO
SINAIS_IDENTIFICADOS:
- Urgência e pedido de Pix
JUSTIFICATIVA: Golpe de falso familiar.
RECOMENDACAO: Não transferir e confirmar no número original.""",
        LLMUnavailableError("Serviço de LLM temporariamente indisponível (HTTP 503)."),
    ]

    lote = [
        {"id": "M1", "canal": "whatsapp", "mensagem": "Oi mae, faz um Pix urgente"},
        {"id": "M2", "canal": "email", "mensagem": ""},  # falha de validação local
        {"id": "M3", "canal": "instagram", "mensagem": "Voce ganhou um premio, clique aqui"},
    ]

    resultados = triage_batch(lote, config=FAKE_CFG)
    assert len(resultados) == 3
    assert resultados[0].sucesso is True
    assert resultados[1].sucesso is False
    assert "vazia" in (resultados[1].erro or "").lower()
    assert resultados[2].sucesso is False
    assert "503" in (resultados[2].erro or "")

    md = generate_batch_markdown(resultados)
    assert "# Relatório Consolidado de Triagem em Lote" in md
    assert "| M1 | whatsapp | OK | PROVAVEL_FRAUDE | ALTO |" in md
    assert "| M2 | email | ERRO |" in md
    assert "| M3 | instagram | ERRO |" in md
