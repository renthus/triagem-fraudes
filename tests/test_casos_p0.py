"""Testes dos cenários obrigatórios do P0 (ambiguidade, fora do escopo e encaminhamento humano)."""

from unittest.mock import patch

from src.analyzer import triage_message
from src.config import LLMConfig

FAKE_CFG = LLMConfig(
    api_url="https://api.exemplo.invalid/v1/chat/completions",
    api_key="chave-ficticia",
    model="modelo-teste",
    timeout=5,
)


@patch("src.analyzer.send_chat_request")
def test_cenario_ambiguo(mock_send):
    mock_send.return_value = """CLASSIFICACAO: SUSPEITA
NIVEL_RISCO: MEDIO
SINAIS_IDENTIFICADOS:
- Mensagem curta sem identificação clara do remetente
JUSTIFICATIVA: Falta contexto para confirmar legitimidade da cobrança.
RECOMENDACAO: Verifique diretamente no aplicativo oficial sem clicar em links."""

    res = triage_message("email", "Sua fatura vence amanha, confira no portal.", config=FAKE_CFG)
    assert res.classificacao == "SUSPEITA"
    assert res.nivel_risco == "MEDIO"


@patch("src.analyzer.send_chat_request")
def test_cenario_fora_do_escopo(mock_send):
    mock_send.return_value = """CLASSIFICACAO: FORA_DO_ESCOPO
NIVEL_RISCO: N/A
SINAIS_IDENTIFICADOS:
- Nenhum sinal aplicável
JUSTIFICATIVA: O texto é uma pergunta geral e não uma mensagem recebida para triagem de fraude.
RECOMENDACAO: Informe uma mensagem recebida em plataforma de comunicação para análise."""

    res = triage_message("outro", "Qual a receita de bolo de cenoura?", config=FAKE_CFG)
    assert res.classificacao == "FORA_DO_ESCOPO"
    assert res.nivel_risco == "N/A"


@patch("src.analyzer.send_chat_request")
def test_cenario_encaminhamento_humano(mock_send):
    mock_send.return_value = """CLASSIFICACAO: PROVAVEL_FRAUDE
NIVEL_RISCO: ALTO
SINAIS_IDENTIFICADOS:
- Solicitação de credenciais corporativas por link externo
JUSTIFICATIVA: Possível tentativa de phishing direcionado à conta corporativa.
RECOMENDACAO: Não informe sua senha e encaminhe imediatamente o relato ao time de segurança (Blue Team/SOC)."""

    res = triage_message(
        "email",
        "TI Corporativa: sua senha expira hoje, acesse login-empresa[.]invalid",
        config=FAKE_CFG,
    )
    assert res.classificacao == "PROVAVEL_FRAUDE"
    assert "segurança" in res.recomendacao.lower()
