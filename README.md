# Análise Exploratória Autônoma

Pipeline em Python para analisar bases CSV, gerar métricas estruturadas em JSON, produzir um relatório executivo padronizado com a API do Google Gemini (usando *Structured Outputs* e fallback automático de modelos) e enviar o resultado por e-mail via Gmail.

O script foi construído para o esquema do CSV específico deste projeto; para utilizá-lo com outra base, basta ajustar as colunas de negócio em `src/analysis.py`.

## Estrutura de pastas

```text
Análise_Exploratória/
├── .gitignore               # Regras de arquivos ignorados pelo Git
├── README.md                # Documentação do projeto
└── src/
    ├── .env                 # Credenciais locais (não versionado)
    ├── main.py              # Orquestrador principal do fluxo
    ├── analysis.py          # Cálculos estatísticos, nulos, duplicatas, outliers e exportação JSON
    ├── ai.py                # Engenharia de prompt + Structured Outputs na API Gemini com fallback de modelos
    ├── model_list.py        # Listagem e filtragem dinâmica dos modelos Gemini disponíveis
    ├── send_mail.py         # Envio do relatório por e-mail (texto e HTML) via SMTP SSL
    ├── data/
    │   └── data.csv         # Base de entrada
    └── docs/
        ├── dados.json       # Métricas estruturadas geradas pelo analysis.py
        └── relatorio.txt    # Relatório executivo gerado pelo ai.py
```

## O que o código faz

1. **Análise (`src/analysis.py`):** lê `src/data/data.csv`, calcula estatísticas descritivas (média, mediana, desvio padrão e coeficiente de variação), identifica outliers relevantes via IQR (> 5%), verifica valores nulos e duplicatas, calcula indicadores de faturamento (bruto, líquido, top produtos, canais e estados) e comportamento temporal (faturamento anual e melhores/piores meses), salvando o resumo em `src/docs/dados.json`.
2. **IA e Padronização (`src/ai.py` + `src/model_list.py`):**
   - Compacta o JSON para reduzir o consumo de tokens e latência.
   - Lista dinamicamente os modelos textuais disponíveis na API Gemini (filtrando modelos Gemma e não textuais) e aplica **fallback automático** caso algum modelo apresente *timeout*, erro `503` ou limite de cota (`429`).
   - Utiliza **Engenharia de Prompt** (`system_instruction`, delimitadores XML, exemplo *few-shot* e `temperature=0.1`) aliada a **Structured Outputs** (`Pydantic` + `response_schema`) para gerar um relatório executivo curto, padronizado e fiel aos dados em `src/docs/relatorio.txt`.
3. **E-mail (`src/send_mail.py`):** lê `src/docs/relatorio.txt`, valida o endereço informado no terminal e envia o relatório em formato texto plano e HTML estilizado via SMTP SSL.

## Assuntos, Stacks e Conceitos Aprendidos

- **Linguagem e Ambiente:** Python, modularização de pacotes, gerenciamento de dependências com `pip` e variáveis de ambiente com `python-dotenv` (`.env` e `.gitignore` para proteção de credenciais).
- **Análise Exploratória de Dados (EDA):** leitura e manipulação de CSV com `pandas` e `numpy`, estatística descritiva (média, mediana, desvio padrão e CV), detecção de outliers via método IQR, tratamento de valores nulos e duplicatas, indicadores comerciais, séries temporais (`resample`) e serialização em JSON.
- **Inteligência Artificial Generativa e Engenharia de Prompt:** integração com `google-genai`, separação de `system_instruction`, *few-shot prompting*, delimitação e compactação de contexto JSON, **Structured Outputs** com `pydantic` (`response_schema`) e resiliência com listagem dinâmica e fallback automático de modelos.
- **Automação e Envio de E-mails:** envio automatizado de relatórios em texto e HTML seguro (`html.escape`) via SMTP SSL usando `redmail` e autenticação com Senha de App do Gmail.

## Instalação e configuração

1. Instale as dependências:

```powershell
pip install pandas numpy python-dotenv google-genai pydantic redmail
```

2. Crie o arquivo `src/.env`:

```env
GEMINI_API_KEY=sua_chave_da_api_gemini
GMAIL_USERNAME=seu_email@gmail.com
GMAIL_APP_PASSWORD=sua_senha_de_app
```

> Para o Gmail, utilize uma **Senha de App** com a verificação em duas etapas ativada (não a senha normal da sua conta). Basta pesquisar "Senhas de app Gmail" e seguir o passo a passo, ou acessar diretamente [este link](https://myaccount.google.com/apppasswords) para criar a senha.

## Execução

Na raiz do projeto (`Análise_Exploratória`), execute:

```powershell
python src/main.py
```

## Atenção

Nunca versione o arquivo `.env` nem chaves de API no GitHub. Confirme que `.env`, `.venv/` e `__pycache__/` estão listados no `.gitignore`.
