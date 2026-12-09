"""Interface de linha de comando (CLI) — Marco 1 (Básico)."""

import argparse
import sys

from src.llm_client import analyze_message
from src.prompts import DISCLAIMER


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Triagem preliminar de fraudes e engenharia social em mensagens."
    )
    parser.add_argument(
        "--canal",
        help="Plataforma onde a mensagem foi recebida (ex.: whatsapp, email, instagram, linkedin).",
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


def main() -> int:
    args = parse_args()

    canal = args.canal or input("Canal (whatsapp/email/instagram/linkedin/outro): ").strip()
    mensagem = args.mensagem or input("Texto da mensagem: ").strip()
    contexto = args.contexto

    if not canal or not mensagem:
        print("Erro: informe o canal e o texto da mensagem.", file=sys.stderr)
        return 1

    resultado = analyze_message(canal=canal, mensagem=mensagem, contexto=contexto)
    print("\n--- Resultado da Triagem ---")
    print(resultado)
    print(f"\n{DISCLAIMER}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
