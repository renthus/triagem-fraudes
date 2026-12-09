# P0 — Triagem Multicanal de Fraudes e Engenharia Social

Aplicação Python local de linha de comando (CLI) que utiliza um único LLM via API REST para realizar triagem preliminar de mensagens textuais recebidas em diferentes plataformas (WhatsApp, e-mail, Instagram, Facebook, LinkedIn, SMS, etc.), identificando sinais de fraude/engenharia social e sugerindo cuidados iniciais.

## Pré-requisitos
- Python 3.10 ou superior
- Acesso ao LLM institucional configurado via variáveis de ambiente

## Instalação e Configuração

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edite o arquivo `.env` e preencha `LLM_API_KEY` (nunca versione o arquivo `.env`).

## Como Executar (Marco 1 — Básico)

Modo com argumentos:
```bash
python3 -m src.cli --canal whatsapp --mensagem "Oi mae, troquei de numero, preciso pagar um boleto urgente de R$ 850, faz um Pix"
```

Modo interativo (o terminal solicita o canal e a mensagem):
```bash
python3 -m src.cli
```

## Limitações Conhecidas
- **Análise exclusivamente textual:** o sistema não acessa links, não consulta reputação de domínios/IPs em tempo real e não analisa imagens, prints ou anexos.
- **Papel informacional e preliminar:** o resultado é apenas apoio à decisão e não substitui verificação pelos canais oficiais ou análise especializada de segurança.
- **Privacidade:** utilize apenas mensagens fictícias/sintéticas nos testes e demonstrações.
