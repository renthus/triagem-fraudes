"""Formatação de saída no terminal e geração de relatório consolidado em Markdown."""

from collections import Counter

from src.analyzer import BatchItemResult
from src.prompts import DISCLAIMER
from src.validator import AnalysisResult


def format_terminal_output(result: AnalysisResult) -> str:
    """Formata o resultado individual validado para exibição legível no terminal."""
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


def generate_batch_markdown(results: list[BatchItemResult]) -> str:
    """Gera relatório consolidado em Markdown a partir dos resultados de um lote."""
    total = len(results)
    sucessos = sum(1 for r in results if r.sucesso)
    falhas = total - sucessos
    riscos = Counter(
        r.resultado.nivel_risco for r in results if r.sucesso and r.resultado is not None
    )

    linhas = [
        "# Relatório Consolidado de Triagem em Lote",
        "",
        f"> {DISCLAIMER}",
        "",
        "## Resumo",
        f"- **Total de itens:** {total}",
        f"- **Analisados com sucesso:** {sucessos}",
        f"- **Falhas isoladas:** {falhas}",
        f"- **Distribuição por risco:** ALTO={riscos.get('ALTO', 0)}, "
        f"MEDIO={riscos.get('MEDIO', 0)}, BAIXO={riscos.get('BAIXO', 0)}, "
        f"N/A={riscos.get('N/A', 0)}",
        "",
        "## Resultados Detalhados",
        "",
        "| ID | Canal | Status | Classificação | Risco | Observação / Recomendação |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]

    for item in results:
        if item.sucesso and item.resultado is not None:
            rec = item.resultado.recomendacao.replace("|", "/")
            linhas.append(
                f"| {item.item_id} | {item.canal} | OK | "
                f"{item.resultado.classificacao} | {item.resultado.nivel_risco} | {rec} |"
            )
        else:
            err = (item.erro or "Erro desconhecido").replace("|", "/")
            linhas.append(
                f"| {item.item_id} | {item.canal} | ERRO | - | - | {err} |"
            )

    linhas.append("")
    return "\n".join(linhas)
