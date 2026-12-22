# Análise Exploratória Autônoma

Pipeline em Python para analisar bases CSV, gerar métricas estruturadas em JSON, produzir um relatório executivo com a API do Google Gemini (com fallback automático de modelos) e enviar o resultado por e-mail via Gmail. O script funciona apenas com o CSV específico que gerei para este projeto. Para que ele funcione com outra base, é preciso ajustar alguns parâmetros.

Fiz esse projeto para estudar um pouco sobre 

## Estrutura de pastas

```text
Análise_Exploratória/
├── .gitignore               # Regras de arquivos ignorados pelo Git
├── README.md                # Documentação do projeto
├── src/
│   ├── .env                 # Credenciais locais (não versionado)
│   ├── main.py              # Orquestrador principal do fluxo
│   ├── analysis.py          # Cálculos estatísticos, nulos, duplicatas, outliers e exportação JSON
│   ├── ai.py                # Montagem do prompt, chamada à API Gemini e geração do relatório
│   ├── model_list.py        # Listagem e filtragem dos modelos Gemini disponíveis
│   └── send_mail.py         # Envio do relatório por e-mail (texto e HTML) via SMTP SSL
├── data/
│   └── data.csv             # Base de entrada
└── docs/
    ├── dados.json           # Métricas estruturadas geradas pelo analysis.py
    └── relatorio.txt        # Relatório executivo gerado pelo ai.py
```

## O que o código faz

1. **Análise (`analysis.py`):** lê `data/data.csv`, calcula estatísticas descritivas (média, mediana, desvio padrão e CV), identifica outliers via IQR, verifica nulos e duplicatas, calcula indicadores de faturamento e comportamento temporal, e salva o resumo em `docs/dados.json`.
2. **IA (`ai.py` + `model_list.py`):** lista os modelos de texto disponíveis na API Gemini (ignorando modelos Gemma e não textuais), tenta gerar um relatório executivo curto com fallback automático e salva em `docs/relatorio.txt`. Fui obrigado a fazer dessa forma pois, durante os testes e a construção do código, quando eu colocava um modelo genérico para rodar, ele sempre dava erro de timeout ou unavailable. Cheguei a tratar essa situação com modelos menos usados, mas mesmo assim continuava apresentando erros; por isso, optei por listar todos os modelos disponíveis e testar um por um até encontrar um que funcionasse.
3. **E-mail (`send_mail.py`):** lê `docs/relatorio.txt` e envia para o destinatário informado no terminal. Poderia ter colocado um e-mail fixo, como vi em outros exemplos, mas preferi manter a inserção do e-mail pelo usuário no próprio código; acho que assim funciona melhor.

## Assuntos Aprendidos

- **Linguagem e Ambiente:** Python, gerenciamento de dependências com `pip` e variáveis de ambiente com `python-dotenv` (`.env` e `.gitignore` para proteção de credenciais).
- **Análise Exploratória de Dados (EDA):** manipulação e leitura de CSV com `pandas` e `numpy`, estatística descritiva (média, mediana, desvio padrão e coeficiente de variação), detecção de outliers via método IQR, tratamento de valores nulos e duplicatas, indicadores de faturamento e análise temporal, além de serialização de resultados em JSON.
- **Inteligência Artificial Generativa:** integração com a API do Google Gemini (`google-genai`), engenharia de prompt com dados estruturados, listagem/filtragem dinâmica de modelos e estratégia de fallback automático para lidar com indisponibilidade e timeouts.
- **Automação e Envio de E-mails:** envio automatizado de relatórios em texto e HTML via SMTP SSL usando `redmail` e autenticação com Senha de App do Gmail.

## Instalação e configuração

1. Instale as dependências:

```powershell
pip install pandas numpy python-dotenv google-genai redmail
```

2. Crie o arquivo `src/.env`:

```.env
GEMINI_API_KEY=sua_chave_da_api_gemini
GMAIL_USERNAME=seu_email@gmail.com
GMAIL_APP_PASSWORD=sua_senha_de_app
```

> Para o Gmail, utilize uma **Senha de App** com a verificação em duas etapas ativada (não a senha normal da sua conta). Basta pesquisar "Senhas de app Gmail" e seguir o passo a passo, ou acessar diretamente [este link](https://myaccount.google.com/apppasswords) para criar a senha.

## Execução

Na raiz do projeto (`Análise_Exploratória`), execute:

```bash
python src/main.py
```

## Atenção

Nunca versione o arquivo `.env` nem chaves de API no GitHub. Confirme que `.env`, `.venv/` e `__pycache__/` estão listados no `.gitignore`.