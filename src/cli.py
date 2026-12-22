"""Interface de linha de comando (CLI) — Marco 3 (Avançado)."""

import argparse
import json
from pathlib import Path
import sys

from src.analyzer import triage_batch, triage_message
from src.config import ConfigError, configure_logging, load_config
from src.llm_client import LLMClientError
from src.reporter import format_terminal_output, generate_batch_markdown
from src.validator import CANAIS_VALIDOS, ResponseFormatError, ValidationError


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
    parser.add_argument(
        "--lote",
        help="Caminho para arquivo JSON com lista de mensagens fictícias para triagem em lote.",
    )
    parser.add_argument(
        "--saida",
        help="Caminho do arquivo Markdown para salvar o relatório consolidado do lote.",
    )
    return parser.parse_args()


def _run_batch(lote_path: str, saida_path: str | None) -> int:
    path = Path(lote_path)
    if not path.is_file():
        print(f"Erro: arquivo de lote não encontrado: {lote_path}", file=sys.stderr)
        return 1

    try:
        items = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(items, list) or not items:
            raise ValueError("O arquivo JSON de lote deve conter uma lista não vazia.")
    except (OSError, ValueError) as exc:
        print(f"Erro ao ler arquivo de lote: {exc}", file=sys.stderr)
        return 1

    try:
        cfg = load_config()
    except ConfigError as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    configure_logging(cfg.log_level)
    resultados = triage_batch(items, config=cfg)
    markdown = generate_batch_markdown(resultados)

    if saida_path:
        Path(saida_path).write_text(markdown, encoding="utf-8")
        print(f"Relatório consolidado salvo em: {saida_path}")
    else:
        print(markdown)
    return 0


def main() -> int:
    args = parse_args()

    if args.lote:
        return _run_batch(args.lote, args.saida)

    canal = args.canal if args.canal is not None else input(
        f"Canal ({'/'.join(CANAIS_VALIDOS)}): "
    )
    mensagem = args.mensagem if args.mensagem is not None else input("Texto da mensagem: ")

    try:
        cfg = load_config()
        configure_logging(cfg.log_level)
        resultado = triage_message(
            canal=canal,
            mensagem=mensagem,
            contexto=args.contexto,
            config=cfg,
        )
    except (ValidationError, ConfigError, LLMClientError, ResponseFormatError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 1

    print(format_terminal_output(resultado))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
