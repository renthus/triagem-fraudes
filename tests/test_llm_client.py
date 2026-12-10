"""Testes de configuração e falhas técnicas de comunicação com o LLM (simulados com mocks)."""

from unittest.mock import MagicMock, patch
import pytest
import requests

from src.config import ConfigError, LLMConfig, load_config
from src.llm_client import (
    LLMAuthenticationError,
    LLMClientError,
    LLMTimeoutError,
    LLMUnavailableError,
    send_chat_request,
)


@pytest.fixture
def fake_config() -> LLMConfig:
    return LLMConfig(
        api_url="https://api.exemplo.invalid/v1/chat/completions",
        api_key="chave-ficticia-para-teste",
        model="modelo-teste",
        timeout=5,
    )


def test_load_config_credencial_ausente(monkeypatch):
    monkeypatch.setattr("src.config.load_dotenv", lambda: None)
    monkeypatch.setenv("LLM_API_URL", "https://api.exemplo.invalid/v1/chat/completions")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    with pytest.raises(ConfigError, match="Credencial ausente"):
        load_config(require_api_key=True)


def test_load_config_url_invalida(monkeypatch):
    monkeypatch.setattr("src.config.load_dotenv", lambda: None)
    monkeypatch.setenv("LLM_API_URL", "ftp://invalido")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.setenv("LLM_API_KEY", "chave-ficticia")

    with pytest.raises(ConfigError, match="LLM_API_URL"):
        load_config()


@patch("src.llm_client.requests.post")
def test_send_chat_request_credencial_invalida_401(mock_post, fake_config):
    mock_resp = MagicMock(status_code=401)
    mock_post.return_value = mock_resp

    with pytest.raises(LLMAuthenticationError, match="Credencial inválida"):
        send_chat_request(fake_config, "sys", "usr")


@patch("src.llm_client.requests.post")
def test_send_chat_request_indisponivel_503(mock_post, fake_config):
    mock_resp = MagicMock(status_code=503)
    mock_post.return_value = mock_resp

    with pytest.raises(LLMUnavailableError, match="indisponível"):
        send_chat_request(fake_config, "sys", "usr")


@patch("src.llm_client.requests.post", side_effect=requests.exceptions.Timeout)
def test_send_chat_request_timeout(mock_post, fake_config):
    with pytest.raises(LLMTimeoutError, match="Tempo limite"):
        send_chat_request(fake_config, "sys", "usr")


@patch("src.llm_client.requests.post", side_effect=requests.exceptions.ConnectionError)
def test_send_chat_request_falha_comunicacao(mock_post, fake_config):
    with pytest.raises(LLMUnavailableError, match="Falha de comunicação"):
        send_chat_request(fake_config, "sys", "usr")


@patch("src.llm_client.requests.post")
def test_send_chat_request_json_inesperado(mock_post, fake_config):
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = {"inesperado": True}
    mock_post.return_value = mock_resp

    with pytest.raises(LLMClientError, match="formato JSON inesperado"):
        send_chat_request(fake_config, "sys", "usr")
