# P0 — Triagem Multicanal de Fraudes e Engenharia Social

Aplicação Python local de linha de comando (CLI) que utiliza um único LLM via API REST para realizar triagem preliminar de mensagens textuais recebidas em diferentes plataformas (`whatsapp`, `email`, `instagram`, `facebook`, `linkedin`, `sms`, `outro`), identificando sinais de fraude/engenharia social e sugerindo cuidados iniciais.

## Problema e Justificativa para Uso de LLM
Pessoas e equipes de segurança recebem diariamente mensagens suspeitas com técnicas variadas de engenharia social (urgência artificial, personificação de familiares, falsos suportes ou vagas). Regras fixas (`if/else` ou regex) não capturam nuances contextuais de linguagem entre diferentes canais — por isso, o uso de um LLM é adequado para interpretar o texto e justificar os sinais encontrados.

## Pré-requisitos
- Python 3.10 ou superior
- Acesso a um provedor de LLM com endpoint OpenAI-compatível (testado com **Google Gemini API — `gemini-3.5-flash-lite`**; também compatível com o LLM institucional `qwen3.5:9b-q4_K_M` em `https://llm-internal.softex:9001/v1/chat/completions`).

## Instalação e Configuração

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edite o arquivo `.env` e preencha `LLM_API_KEY` (nunca versione o `.env`).

## Como Executar

Modo com argumentos:
```bash
python3 -m src.cli --canal whatsapp --mensagem "Oi mae, troquei de numero, preciso pagar um boleto urgente de R$ 850, faz um Pix"
```

Modo interativo:
```bash
python3 -m src.cli
```

## Testes (Reais vs. Simulados)

- **Testes automatizados locais/simulados (sem chamada real ao LLM):** validam entrada vazia, canal inválido, configuração/credencial ausente, credencial inválida (`401`), timeout, indisponibilidade (`503`), resposta malformada e fluxos de triagem com mocks.
  ```bash
  pytest -v
  ```
- **Testes reais (com chamada à API configurada no `.env`):** executados diretamente pela CLI acima com mensagens 100% fictícias.

## Limites do Projeto e Limitações Conhecidas
- **Análise exclusivamente textual:** o sistema não acessa links, não consulta reputação de domínios/IPs em tempo real e não analisa prints ou anexos.
- **Papel informacional e preliminar:** o resultado é apenas apoio à decisão e não substitui verificação pelos canais oficiais ou análise especializada de segurança.
- **Privacidade:** utilize apenas mensagens fictícias/sintéticas nos testes e demonstrações.
