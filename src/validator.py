"""Validação de entradas do usuário e parsing seguro da resposta textual do LLM."""

from dataclasses import dataclass
import re

CANAIS_VALIDOS = (
    "whatsapp",
    "email",
    "instagram",
    "facebook",
    "linkedin",
    "sms",
    "outro",
)
MAX_MENSAGEM_CHARS = 4000
CLASSIFICACOES_VALIDAS = {
    "PROVAVEL_FRAUDE",
    "SUSPEITA",
    "BAIXO_RISCO",
    "FORA_DO_ESCOPO",
}
NIVEIS_RISCO_VALIDOS = {"ALTO", "MEDIO", "BAIXO", "N/A"}


class ValidationError(Exception):
    """Erro de validação da entrada do usuário."""


class ResponseFormatError(Exception):
    """Erro quando a resposta do LLM está vazia ou fora do formato esperado."""


@dataclass(frozen=True)
class AnalysisResult:
    classificacao: str
    nivel_risco: str
    sinais_identificados: list[str]
    justificativa: str
    recomendacao: str
    resposta_bruta: str


def validate_input(canal: str, mensagem: str, contexto: str = "") -> tuple[str, str, str]:
    """Valida e normaliza canal, mensagem e contexto antes de chamar o LLM."""
    canal_norm = (canal or "").strip().lower()
    mensagem_norm = (mensagem or "").strip()
    contexto_norm = (contexto or "").strip()

    if not canal_norm:
        raise ValidationError(
            f"Canal não informado. Escolha entre: {', '.join(CANAIS_VALIDOS)}."
        )
    if canal_norm not in CANAIS_VALIDOS:
        raise ValidationError(
            f"Canal '{canal_norm}' inválido. Use um destes: {', '.join(CANAIS_VALIDOS)}."
        )
    if not mensagem_norm:
        raise ValidationError("A mensagem não pode estar vazia.")
    if len(mensagem_norm) > MAX_MENSAGEM_CHARS:
        raise ValidationError(
            f"A mensagem excede o limite de {MAX_MENSAGEM_CHARS} caracteres."
        )

    return canal_norm, mensagem_norm, contexto_norm


def parse_llm_response(raw_text: str) -> AnalysisResult:
    """Extrai e valida os campos obrigatórios da resposta textual do LLM."""
    text = (raw_text or "").strip()
    if not text:
        raise ResponseFormatError("O LLM retornou uma resposta vazia.")

    def _extract_field(label: str) -> str:
        match = re.search(rf"^{label}:\s*(.+)$", text, flags=re.MULTILINE)
        return match.group(1).strip() if match else ""

    classificacao = _extract_field("CLASSIFICACAO").upper()
    nivel_risco = _extract_field("NIVEL_RISCO").upper()
    justificativa = _extract_field("JUSTIFICATIVA")
    recomendacao = _extract_field("RECOMENDACAO")

    sinais: list[str] = []
    sinais_block = re.search(
        r"^SINAIS_IDENTIFICADOS:\s*\n(.*?)(?=^JUSTIFICATIVA:|\Z)",
        text,
        flags=re.MULTILINE | re.DOTALL,
    )
    if sinais_block:
        for line in sinais_block.group(1).splitlines():
            item = line.strip().lstrip("-•*").strip()
            if item:
                sinais.append(item)

    if classificacao not in CLASSIFICACOES_VALIDAS:
        raise ResponseFormatError(
            f"Resposta do LLM fora do formato esperado (CLASSIFICACAO inválida: '{classificacao}')."
        )
    if nivel_risco not in NIVEIS_RISCO_VALIDOS:
        raise ResponseFormatError(
            f"Resposta do LLM fora do formato esperado (NIVEL_RISCO inválido: '{nivel_risco}')."
        )
    if not justificativa or not recomendacao:
        raise ResponseFormatError(
            "Resposta do LLM incompleta: campos JUSTIFICATIVA e RECOMENDACAO são obrigatórios."
        )

    return AnalysisResult(
        classificacao=classificacao,
        nivel_risco=nivel_risco,
        sinais_identificados=sinais,
        justificativa=justificativa,
        recomendacao=recomendacao,
        resposta_bruta=text,
    )
