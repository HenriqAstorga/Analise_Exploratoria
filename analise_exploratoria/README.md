# Análise Exploratória Autônoma

Pipeline em Python para analisar bases CSV, gerar métricas estruturadas em JSON, produzir um relatório executivo com a API do Google Gemini (com fallback automático de modelos) e enviar o resultado por e-mail via Gmail.

## Estrutura de pastas

```text
analise/
├── analise_exploratoria/
│   ├── .env                 # Credenciais locais (não versionado)
│   ├── .gitignore           # Regras de arquivos ignorados pelo Git
│   ├── main.py              # Orquestrador principal do fluxo
│   ├── analysis.py          # Cálculos estatísticos, nulos, duplicatas, outliers e exportação JSON
│   ├── ai.py                # Montagem do prompt, chamada à API Gemini e geração do relatório
│   ├── model_list.py        # Listagem e filtragem dos modelos Gemini disponíveis
│   ├── send_mail.py         # Envio do relatório por e-mail (texto e HTML) via SMTP SSL
│   └── README.md            # Documentação do projeto
├── data/
│   └── data.csv             # Base de entrada
└── docs/
    ├── dados.json           # Métricas estruturadas geradas pelo analysis.py
    └── relatorio.txt        # Relatório executivo gerado pelo ai.py
```

## O que o código faz

1. **Análise (`analysis.py`):** lê `data/data.csv`, calcula estatísticas descritivas (média, mediana, desvio padrão e CV), identifica outliers via IQR, verifica nulos e duplicatas, calcula indicadores de faturamento e comportamento temporal, e salva o resumo em `docs/dados.json`.
2. **IA (`ai.py` + `model_list.py`):** lista os modelos de texto disponíveis na API Gemini (ignorando modelos Gemma e não textuais), tenta gerar um relatório executivo curto com fallback automático e salva em `docs/relatorio.txt`.
3. **E-mail (`send_mail.py`):** lê `docs/relatorio.txt` e envia para o destinatário configurado em `EMAIL_DESTINATARIO` no `.env` (ou informado no terminal).

## Instalação e configuração

1. Instale as dependências:

```bash
pip install pandas numpy python-dotenv google-genai redmail
```

2. Crie o arquivo `analise_exploratoria/.env`:

```dotenv
GEMINI_API_KEY=sua_chave_da_api_gemini
GMAIL_USERNAME=seu_email@gmail.com
GMAIL_APP_PASSWORD=sua_senha_de_app
EMAIL_DESTINATARIO=destinatario@exemplo.com
```

> Para o Gmail, utilize uma **Senha de App** com a verificação em duas etapas ativada (não a senha normal da conta).

## Execução

Na raiz do projeto (`analise/`), execute:

```bash
python analise_exploratoria/main.py
```

## Segurança

Nunca versione o arquivo `.env` nem chaves de API no GitHub. Confirme que `.env`, `.venv/` e `__pycache__/` estão listados no `.gitignore`.
