# P0 — Triagem Multicanal de Fraudes e Engenharia Social

Aplicação Python local de linha de comando (CLI) que utiliza um único LLM via API REST para realizar triagem preliminar de mensagens textuais recebidas em diferentes plataformas (`whatsapp`, `email`, `instagram`, `facebook`, `linkedin`, `sms`, `outro`), identificando sinais de fraude/engenharia social e sugerindo cuidados iniciais.

## 1. Problema, Público e Justificativa para Uso de LLM
- **Problema:** Usuários finais e analistas de segurança (Blue Team) recebem diariamente mensagens suspeitas em múltiplos canais com técnicas variadas de engenharia social (urgência artificial, personificação de familiares, falsos sorteios, falsas vagas e phishing corporativo).
- **Público:** Pessoas físicas e analistas de triagem inicial que precisam avaliar rapidamente o risco textual de uma mensagem antes de clicar em links ou realizar transferências.
- **Por que usar LLM:** Diferente de regras fixas (`if/else` ou regex), detectar manipulação linguística, contexto do canal e sinais sutis de engenharia social exige compreensão semântica do texto.

## 2. Estrutura do Repositório
```text
triagem-fraudes/
├── .env.example                  # Modelo de variáveis de ambiente (sem segredos)
├── .gitignore                    # Protege .env, .venv, __pycache__ e saídas locais
├── README.md                     # Guia de instalação, uso, testes e limitações
├── RELATORIO_EXECUCAO.md         # Relatório principal (decisões, testes, falhas e uso de IA)
├── pytest.ini                    # Configuração do pytest
├── requirements.txt              # Dependências declaradas
├── data/samples/
│   └── lote_ficticio.json        # Amostra 100% fictícia para triagem em lote
├── src/
│   ├── config.py                 # Carregamento/validação do .env e configuração de logging
│   ├── prompts.py                # Prompt de sistema, formato estruturado e disclaimer
│   ├── validator.py              # Validação de entrada e parsing seguro da saída do LLM
│   ├── llm_client.py             # Cliente REST com tratamento de erros e logs seguros
│   ├── analyzer.py               # Orquestração individual e em lote resiliente
│   ├── reporter.py               # Formatação no terminal e relatório consolidado em Markdown
│   └── cli.py                    # Ponto de entrada CLI (única mensagem e lote)
└── tests/
    ├── test_validator.py         # Validação de entrada e parsing de saída
    ├── test_llm_client.py        # Credencial ausente/inválida, timeout, 503 e falha de rede
    ├── test_casos_p0.py          # Ambiguidade, fora do escopo e encaminhamento humano
    └── test_batch_and_reporter.py # Parametrização externa, lote resiliente e relatório MD
```

## 3. Ambiente, Versão do Python e Bibliotecas
- **Python:** 3.10+ (validado em Python 3.13.5 em Linux)
- **Principais bibliotecas (`requirements.txt`):**
  - `requests>=2.31.0,<3.0.0` (requisições HTTP REST)
  - `python-dotenv>=1.0.0,<2.0.0` (carregamento seguro de `.env`)
  - `pytest>=8.0.0,<9.0.0` (testes automatizados locais e simulados)

## 4. Instalação e Configuração
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edite o arquivo `.env` com suas credenciais (nunca versione o `.env`):
- **Provedor usado nos testes reais:** Google Gemini API (endpoint OpenAI-compatível `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`, modelo `gemini-3.5-flash-lite`).
- **Compatibilidade institucional:** também compatível com o LLM institucional SOFTEX/Devel (`https://llm-internal.softex:9001/v1/chat/completions`, modelo `qwen3.5:9b-q4_K_M`).
- **Parametrização externa sem alterar o código:** `LLM_TIMEOUT`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS` e `LOG_LEVEL`.

## 5. Como Executar

### Triagem individual (argumentos)
```bash
python3 -m src.cli --canal whatsapp --mensagem "Oi mae, troquei de numero, preciso pagar um boleto urgente de R$ 850, faz um Pix"
```

### Triagem individual (modo interativo)
```bash
python3 -m src.cli
```

### Triagem em lote (Nível Avançado)
```bash
python3 -m src.cli --lote data/samples/lote_ficticio.json --saida relatorio_lote.md
```

### Exemplo de Saída
```text
--- Resultado da Triagem ---
Classificação: PROVAVEL_FRAUDE
Nível de risco: ALTO
Sinais identificados:
  - Uso de pretexto de troca de número por um suposto familiar.
  - Senso de urgência associado a solicitação de dinheiro.
  - Pedido direto de transferência via Pix.
Justificativa: O texto apresenta o golpe clássico de falso familiar no WhatsApp.
Recomendação: Não realize transferência; confirme pelo número original conhecido.

AVISO: Análise preliminar de caráter informacional baseada apenas no texto fornecido.
```

## 6. Testes (Reais vs. Simulados)
- **Testes automatizados locais e simulados (sem chamada real ao LLM):** cobrem validação de entrada, entrada vazia, credencial ausente/inválida (`401`), indisponibilidade (`503`), timeout, falha de rede, resposta malformada, parametrização externa, lote resiliente e geração de relatório.
  ```bash
  pytest -v
  ```
- **Testes reais (com chamada à API configurada no `.env`):** executados via CLI com mensagens 100% fictícias (comandos da seção 5).

## 7. Limites do Projeto e Limitações Conhecidas
- **Escopo P0:** aplicação Python local de terminal com 1 LLM, sem interface web, banco de dados, RAG ou agentes autônomos.
- **Análise exclusivamente textual:** não acessa links, não consulta reputação de domínios/IPs em tempo real e não analisa prints ou anexos.
- **Papel informacional e preliminar:** não substitui verificação pelos canais oficiais ou análise especializada de segurança.
- **Privacidade:** utilize exclusivamente dados fictícios/sintéticos em testes, repositórios e vídeos.

## 8. Artefatos Complementares
- Relatório de execução: [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md)
- Vídeo de demonstração (YouTube não listado, até 5 min): _[inserir link após gravação]_
