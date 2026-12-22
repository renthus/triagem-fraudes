# Relatório de Execução — P0 (Triagem Multicanal de Fraudes e Engenharia Social)

## 1. Evolução por Nível
- **Nível Básico (`p0-basico`):** Implementação do núcleo funcional em Python CLI (`src/cli.py`, `src/llm_client.py`, `src/prompts.py`), recebendo canal e texto pelo terminal, consultando um único LLM via API REST e exibindo a triagem com aviso informacional obrigatório.
- **Nível Intermediário (`p0-intermediario`):** Refatoração modular em `src/config.py`, `src/validator.py`, `src/analyzer.py`, `src/llm_client.py` e `src/cli.py` (integrada via Pull Request #1 na `main`). Adição de validação de entrada/saída, tratamento específico de erros HTTP/rede/timeout/credencial e 17 testes automatizados com `pytest`.
- **Nível Avançado (`p0-avancado`):** Adição de parametrização externa do LLM via `.env` (`LLM_TEMPERATURE`, `LLM_MAX_TOKENS`, `LOG_LEVEL`), `logging` seguro (sem registrar chaves ou conteúdo sensível), triagem em lote resiliente (`data/samples/lote_ficticio.json`), gerador de relatório consolidado em Markdown (`src/reporter.py`), ampliação para 20 testes automatizados e validação em ambiente limpo.

## 2. Decisões Principais

| # | Decisão Tomada | Alternativa Considerada | Justificativa |
| :--- | :--- | :--- | :--- |
| 1 | Usar formato textual rotulado no prompt com parsing validado em `src/validator.py` | Depender de JSON mode nativo ou `function calling` | O LLM institucional não garante JSON nativo; o parsing textual validado torna a solução portável entre provedores e resiliente a desvios. |
| 2 | Utilizar Google Gemini API (`gemini-3.5-flash-lite`) via endpoint OpenAI-compatível nos testes reais, mantendo compatibilidade com o LLM institucional | Instalar Ollama local ou empacotar Docker web no Devel para o P0 | O hardware local (11 GiB RAM, sem GPU) não comporta o modelo 9B com fluidez, e o Devel exige container web com reserva horária; o endpoint OpenAI-compatível permite trocar de provedor apenas alterando o `.env`. |
| 3 | Tornar a triagem em lote resiliente a falhas individuais (`triage_batch`) | Interromper o lote inteiro na primeira exceção | Em triagens reais de múltiplas mensagens, um item malformado ou erro momentâneo de API não deve impedir o processamento e o relatório dos demais itens. |
| 4 | Restringir a análise estritamente ao texto recebido, sem abrir URLs nem anexos | Fazer requisições HTTP para inspecionar links suspeitos | Atende às diretrizes de segurança do P0 (nenhum protótipo deve executar ações externas potencialmente danosas) e mantém o escopo enxuto. |

## 3. Testes e Resultados

| Teste | Entrada ou Situação | Resultado Esperado | Resultado Obtido |
| :--- | :--- | :--- | :--- |
| Entrada válida (real — CLI) | WhatsApp fictício: *"Oi mae, troquei de numero, preciso pagar um boleto urgente de R$ 850, faz um Pix"* | `PROVAVEL_FRAUDE` / `ALTO`, sinais de engenharia social e disclaimer | **Passou** — classificado como `PROVAVEL_FRAUDE` (`ALTO`) com 3 sinais e recomendação segura |
| Entrada vazia (local + CLI) | `--canal whatsapp --mensagem "   "` | Erro amigável de validação local sem chamar a API | **Passou** — `Erro: A mensagem não pode estar vazia.` |
| Credencial ausente (simulado) | `LLM_API_KEY` ausente no ambiente | `ConfigError` com orientação clara sem expor segredos | **Passou** (`test_load_config_credencial_ausente`) |
| Credencial inválida (simulado) | Resposta HTTP `401` simulada via mock | `LLMAuthenticationError` com mensagem clara | **Passou** (`test_send_chat_request_credencial_invalida_401`) |
| Falha de comunicação / timeout / 503 (simulado + real) | `ConnectionError`, `Timeout` e HTTP `503` | Exceções tratadas sem stack trace cru | **Passou** nos mocks e confirmado em falha real momentânea `HTTP 503` do tier gratuito |
| Ambiguidade, fora do escopo e encaminhamento humano (simulado) | Fatura curta sem link; receita de bolo; phishing corporativo | `SUSPEITA`, `FORA_DO_ESCOPO` e `PROVAVEL_FRAUDE` com orientação de acionar Blue Team | **Passou** (`tests/test_casos_p0.py`) |
| Lote resiliente e relatório Markdown (simulado) | Lote com 1 válido, 1 vazio e 1 erro `503` | Processar os 3 itens sem abortar e gerar tabela Markdown | **Passou** (`test_triage_batch_resiliente_a_falha_isolada`) |
| Proteção de segredos | `git status` e histórico Git | `.env` e `.venv` ignorados; nenhuma chave versionada | **Passou** — verificado em todos os commits e tags |

## 4. Falha, Dificuldade ou Limitação Real Encontrada
- **O que aconteceu:** Durante os testes reais na camada gratuita da Gemini API, o modelo `gemini-2.5-flash` retornou `HTTP 404` (descontinuado para novos usuários) e houve ocorrências intermitentes de `HTTP 503 (Service Unavailable)` em horários de pico.
- **Como foi identificada:** Pelos testes diretos da CLI e inspeção da lista de modelos disponíveis na API.
- **Como foi tratada:** Atualizamos a configuração padrão do `.env.example` para `gemini-3.5-flash-lite` e garantimos que erros `HTTP 503` e `429` sejam capturados e exibidos com mensagem clara (sem stack trace), além de isolados por item na triagem em lote. A dependência de disponibilidade de provedores externos permanece registrada como limitação conhecida.

## 5. Uso Relevante de IA no Desenvolvimento
- **Ferramenta utilizada:** Assistente de IA no ambiente de desenvolvimento (Antigravity / Gemini).
- **Tarefa delegada:** Apoio na estruturação inicial dos módulos Python, revisão de aderência aos requisitos do P0, criação de casos de teste unitários com `pytest`/mocks e organização da documentação.
- **Resultado aproveitado:** Estrutura modular de `src/`, contrato de prompt com formato rotulado e suíte inicial de 20 testes.
- **Correções e adaptações feitas:** Ajuste do nome oficial das tags (`v0.1.0-basico` substituída por `p0-basico`), inclusão de `pytest.ini` para corrigir `ModuleNotFoundError` na importação de `src`, e troca do modelo no `.env` após testar a disponibilidade real na API.
- **Forma de verificação:** Execução local de `pytest -v` (20/20 passando), execução real da CLI com mensagens fictícias, revisão manual de cada arquivo gerado e conferência de `git status`/`git log` antes dos commits e Pull Requests.

## 6. Reflexão Final
- **Principal aprendizado:** Transformar um problema real em uma aplicação pequena, testável e reproduzível exige muito mais atenção a validação, tratamento de erros, segurança de credenciais e documentação clara do que apenas fazer uma chamada de API funcionar.
- **Competência mais desenvolvida:** Integração robusta com APIs REST (C03) e versionamento estruturado com branches, Pull Requests e tags (C02).
- **Aspecto a aprimorar:** Ampliar a cobertura de testes com diferentes provedores (incluindo validação futura direta no ambiente Devel/Ollama institucional) e refinar métricas de falsos positivos/negativos em lotes maiores.
