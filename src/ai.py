import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

import model_list


PROJECT_DIR = Path(__file__).resolve().parent
DOCS_DIR = PROJECT_DIR.parent / "docs"


def generate_ai_report():
    #A função gera um relatório executivo com base nos dados analisados
    

    with open(DOCS_DIR / "dados.json", "r", encoding="utf-8") as file:
        input_data = json.load(file)

    # Carrega o .env a partir de PROJECT_DIR para manter as chaves fora do código-fonte
    load_dotenv(PROJECT_DIR / ".env")
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Configure GEMINI_API_KEY (ou GOOGLE_API_KEY) no arquivo .env do projeto."
        )

    dados_json = json.dumps(input_data, ensure_ascii=False, indent=2)

    system_instruction = """Sua tarefa é atuar como um consultor executivo de dados e gerar um RELATÓRIO DE LEITURA RÁPIDA (máximo de 30 segundos de leitura) em TEXTO PLANO a partir do JSON fornecido.

PÚBLICO-ALVO: Um gestor ocupado que precisa bater o olho, entender o cenário e tomar decisões imediatamente.

REGRAS OBRIGATÓRIAS:
1. Retorne APENAS o texto do relatório. Não utilize JSON, marcações de código (```) nem saudações ou explicações fora do relatório.
2. NUNCA use formatação Markdown: não use **, *, #, ` ou linhas longas de hífen (---). Use títulos em MAIÚSCULAS e marcadores "• ".
3. Use somente valores exatos disponíveis no JSON. Não invente números; quando uma seção não tiver dados, informe objetivamente em 1 linha.
4. Contextualize quantidades com percentual quando disponível, arredondando para 2 casas decimais e preservando formatação legível.
5. Seja direto e objetivo, priorizando os achados que mais impactam decisão financeira, qualidade de dados e operação.

ESTRUTURA DO RELATÓRIO:

1. RESUMO EXECUTIVO E QUALIDADE DOS DADOS
• Síntese geral dos principais números e confiabilidade da base (duplicatas e nulos, com percentuais e impacto).
• Sugestão prática de higienização, se houver risco relevante.

2. ESTATÍSTICAS E OUTLIERS
• Destaques de média vs. mediana, dispersão (CV) e impacto dos valores atípicos.
• Sugestão prática para tratamento ou análise segmentada.

3. PRINCIPAIS INDICADORES E COMPORTAMENTO TEMPORAL
• Destaques de faturamento, principais produtos/canais/regiões e melhores/piores meses por ano.
• Sugestão prática de alocação de recursos ou estratégia comercial.

4. DECISÕES RECOMENDADAS (AÇÃO IMEDIATA)
• Ação 1: [Verbo no infinitivo + o que fazer + resultado esperado]
• Ação 2: [Verbo no infinitivo + o que fazer + resultado esperado]
• Ação 3: [Verbo no infinitivo + o que fazer + resultado esperado]"""

    prompt = f"""Gere o relatório executivo com base nos dados abaixo.

<dados_json>
{dados_json}
</dados_json>"""

    # Define timeout de 30s e apenas 1 tentativa por modelo para pular rápido em caso de erro 503

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=30_000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )

    models = model_list.list_models()
    response = None
    last_error = None

#Aqui temos um loop que fica ativo até um modelo ficar disponível 
    for model_name in models:
        try:
            print(f"Tentando gerar relatório com: {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                # Temperatura baixa (0.2) mantém os números fiéis ao JSON
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.2,
                ),
            )
            print(f"Sucesso com o modelo: {model_name}")
            break
        except Exception as err:
            last_error = err
            print(f"Modelo {model_name} falhou ({err}). Tentando próximo...")

    if response is None:
        raise RuntimeError(
            f"Nenhum modelo disponível conseguiu gerar o relatório. Último erro: {last_error}"
        ) from last_error

    report = (response.text or "").strip()

    DOCS_DIR.mkdir(parents=True, exist_ok=True) 

    report_path = DOCS_DIR / "relatorio.txt"
    with open(report_path, "w", encoding="utf-8") as report_file:
        report_file.write(report)

    print(f"Relatório criado com sucesso em: {report_path}")
    return report
