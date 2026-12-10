"""Testes unitários de validação de entrada e parsing da resposta do LLM (sem chamada real)."""

import pytest

from src.validator import (
    MAX_MENSAGEM_CHARS,
    ResponseFormatError,
    ValidationError,
    parse_llm_response,
    validate_input,
)


def test_validate_input_sucesso():
    canal, msg, ctx = validate_input("WhatsApp", "  Mensagem teste  ", " remetente novo ")
    assert canal == "whatsapp"
    assert msg == "Mensagem teste"
    assert ctx == "remetente novo"


def test_validate_input_mensagem_vazia():
    with pytest.raises(ValidationError, match="vazia"):
        validate_input("whatsapp", "   ")


def test_validate_input_canal_invalido():
    with pytest.raises(ValidationError, match="inválido"):
        validate_input("orkut", "Mensagem qualquer")


def test_validate_input_mensagem_muito_longa():
    with pytest.raises(ValidationError, match="limite"):
        validate_input("email", "a" * (MAX_MENSAGEM_CHARS + 1))


def test_parse_llm_response_valida():
    raw = """CLASSIFICACAO: PROVAVEL_FRAUDE
NIVEL_RISCO: ALTO
SINAIS_IDENTIFICADOS:
- Senso de urgência artificial
- Pedido de Pix para número desconhecido
JUSTIFICATIVA: Combinação típica de golpe de falso familiar.
RECOMENDACAO: Não faça transferência e confirme pelo número antigo."""

    res = parse_llm_response(raw)
    assert res.classificacao == "PROVAVEL_FRAUDE"
    assert res.nivel_risco == "ALTO"
    assert len(res.sinais_identificados) == 2


def test_parse_llm_response_vazia():
    with pytest.raises(ResponseFormatError, match="vazia"):
        parse_llm_response("   ")


def test_parse_llm_response_formato_inesperado():
    with pytest.raises(ResponseFormatError, match="formato esperado"):
        parse_llm_response("Acho que isso parece golpe, tome cuidado.")
