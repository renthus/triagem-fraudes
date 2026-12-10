"""Interface de linha de comando (CLI) — Marco 2 (Intermediário)."""

import argparse
import sys

from src.analyzer import triage_message
from src.config import ConfigError
from src.llm_client import LLMClientError
from src.prompts import DISCLAIMER
from src.validator import AnalysisResult, CANAIS_VALIDOS, ResponseFormatError, ValidationError


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Triagem preliminar de fraudes e engenharia social em mensagens."
    )
    parser.add_argument(
        "--canal",
        help=f"Plataforma de recebimento ({', '.join(CANAIS_VALIDOS)}).",
    )
    parser.add_argument(
        "--mensagem",
        help="Texto da mensagem recebida para análise.",
    )
    parser.add_argument(
        "--contexto",
        default="",
        help="Contexto adicional opcional (ex.: remetente desconhecido).",
    )
    return parser.parse_args()


def format_output(result: AnalysisResult) -> str:
    """Formata o resultado validado para exibição legível no terminal."""
    linhas = [
        "\n--- Resultado da Triagem ---",
        f"Classificação: {result.classificacao}",
        f"Nível de risco: {result.nivel_risco}",
        "Sinais identificados:",
    ]
    if result.sinais_identificados:
        for sinal in result.sinais_identificados:
            linhas.append(f"  - {sinal}")
    else:
        linhas.append("  - Nenhum sinal específico listado.")
    linhas.append(f"Justificativa: {result.justificativa}")
    linhas.append(f"Recomendação: {result.recomendacao}")
    linhas.append(f"\n{DISCLAIMER}")
    return "\n".join(linhas)


def main() -> int:
    args = parse_args()

    canal = args.canal if args.canal is not None else input(
        f"Canal ({'/'.join(CANAIS_VALIDOS)}): "
    )
    mensagem = args.mensagem if args.mensagem is not None else input("Texto da mensagem: ")

    try:
        resultado = triage_message(
            canal=canal,
            mensagem=mensagem,
            contexto=args.contexto,
        )
    except (ValidationError, ConfigError, LLMClientError, ResponseFormatError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    print(format_output(resultado))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
