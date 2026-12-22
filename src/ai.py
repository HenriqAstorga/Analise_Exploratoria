import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

import model_list


class RelatorioExecutivo(BaseModel):
    resumo_executivo_sintese: str = Field(
        description="Síntese geral dos principais números e confiabilidade da base (duplicatas e nulos, com percentuais e impacto)."
    )
    resumo_executivo_higienizacao: str = Field(
        description="Sugestão prática de higienização, se houver risco relevante."
    )
    estatisticas_destaques: str = Field(
        description="Destaques de média vs. mediana, dispersão (CV) e impacto dos valores atípicos."
    )
    estatisticas_sugestao: str = Field(
        description="Sugestão prática para tratamento ou análise segmentada."
    )
    indicadores_destaques: str = Field(
        description="Destaques de faturamento, principais produtos/canais/regiões e melhores/piores meses por ano."
    )
    indicadores_sugestao: str = Field(
        description="Sugestão prática de alocação de recursos ou estratégia comercial."
    )
    acoes_imediatas: list[str] = Field(
        description="Lista com exatamente 3 ações imediatas no formato: Verbo no infinitivo + o que fazer + resultado esperado."
    )


PROJECT_DIR = Path(__file__).resolve().parent
DOCS_DIR = PROJECT_DIR / "docs"


def generate_ai_report() -> str:
    # Gera um relatório executivo estruturado com base nos dados analisados
    json_path = DOCS_DIR / "dados.json"
    if not json_path.is_file():
        raise FileNotFoundError(
            f"Arquivo de métricas não encontrado: {json_path}. "
            "Execute a análise exploratória antes de gerar o relatório."
        )

    with open(json_path, "r", encoding="utf-8") as file:
        input_data = json.load(file)

    # Carrega o .env a partir de PROJECT_DIR para manter as chaves fora do código-fonte
    load_dotenv(PROJECT_DIR / ".env")
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Configure GEMINI_API_KEY (ou GOOGLE_API_KEY) no arquivo .env do projeto."
        )

    dados_json = json.dumps(input_data, ensure_ascii=False, separators=(",", ":"))

    system_instruction = """Sua tarefa é atuar como um consultor executivo de dados e gerar um RELATÓRIO DE LEITURA RÁPIDA (máximo de 30 segundos de leitura) a partir do JSON fornecido, preenchendo exatamente os campos do schema JSON solicitado.

PÚBLICO-ALVO: Um gestor ocupado que precisa bater o olho, entender o cenário e tomar decisões imediatamente.

REGRAS OBRIGATÓRIAS:
1. NUNCA use formatação Markdown nos textos dos campos (não use **, *, #, ` ou ---).
2. Use somente valores exatos disponíveis no JSON. Não invente números; quando uma seção não tiver dados, informe objetivamente em 1 linha.
3. Contextualize quantidades com percentual quando disponível, arredondando para 2 casas decimais e preservando formatação legível (ex.: R$ 1.234,56 e 12,34%).
4. Seja direto e objetivo (1 a 2 frases curtas por campo), priorizando os achados que mais impactam decisão financeira, qualidade de dados e operação.
5. Em acoes_imediatas, forneça exatamente 3 itens no formato: Verbo no infinitivo + o que fazer + resultado esperado.

EXEMPLO DE ESTILO E TOM (valores fictícios apenas para ilustrar formato — NUNCA use os números deste exemplo, use exclusivamente os de <dados_json>):
- resumo_executivo_sintese: "A base apresenta alta confiabilidade operacional, registrando apenas 45 dados duplicados (0,09%), 150 nulos em cidade (0,30%) e 80 nulos em forma de pagamento (0,16%). O faturamento bruto acumulado é de R$ 12.450.000,00 e o faturamento líquido atinge R$ 10.890.000,00."
- resumo_executivo_higienizacao: "Executar a exclusão dos 45 registros duplicados (0,09%) e tratar as lacunas em cidade (0,30%) e pagamento (0,16%) antes de rodar os modelos definitivos de decisão."
- estatisticas_destaques: "Observa-se expressiva assimetria: o valor total médio (R$ 1.850,00) supera a mediana (R$ 740,00), com CV de 142,50% e 9,80% de outliers (4.900 itens)."
- estatisticas_sugestao: "Adotar a mediana como indicador padrão para planejamento financeiro e segmentar os dados por faixa de valor para isolar o efeito dos outliers."
- indicadores_destaques: "Faturamento líquido total de R$ 10.890.000,00 com liderança de Monitor (R$ 2.100.000,00) e Teclado (R$ 1.450.000,00). Vendas concentradas no Aplicativo (R$ 4.200.000,00), tendo PR como principal estado (R$ 2.300.000,00) e pico em novembro/2025 (R$ 1.320.000,00)."
- indicadores_sugestao: "Priorizar a alocação de estoque e investimentos de mídia nos canais e estados líderes, além de planejar ações comerciais para os meses de menor receita."
- acoes_imediatas: ["Eliminar os 45 registros duplicados e tratar os campos nulos para assegurar a integridade dos relatórios operacionais.", "Realocar investimentos de publicidade nos canais e estados líderes para potencializar o retorno financeiro imediato.", "Lançar campanhas promocionais específicas nos meses historicamente mais fracos para estabilizar o faturamento na baixa temporada."]"""

    prompt = f"""Gere o relatório executivo com base nos dados abaixo.

<dados_json>
{dados_json}
</dados_json>"""

    # Define timeout de 60s e apenas 1 tentativa por modelo para acionar o fallback rapidamente em caso de falha
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=60_000,
            retry_options=types.HttpRetryOptions(attempts=1),
        ),
    )

    models = model_list.list_models()
    if not models:
        raise RuntimeError("Nenhum modelo compatível foi retornado pela API Gemini.")

    dados_relatorio = None
    last_error = None

    # Tenta cada modelo disponível até obter uma resposta válida no schema esperado
    for model_name in models:
        try:
            print(f"Tentando gerar relatório com: {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.1,
                    response_mime_type="application/json",
                    response_schema=RelatorioExecutivo,
                ),
            )
            dados_relatorio = RelatorioExecutivo.model_validate_json(response.text or "")
            print(f"Sucesso com o modelo: {model_name}")
            break
        except Exception as err:
            last_error = err
            print(f"Modelo {model_name} falhou ({err}). Tentando próximo...")

    if dados_relatorio is None:
        raise RuntimeError(
            f"Nenhum modelo disponível conseguiu gerar o relatório. Último erro: {last_error}"
        ) from last_error

    acoes_limpas = [
        re.sub(r"^Ação\s*\d+\s*:\s*", "", acao.strip(), flags=re.IGNORECASE)
        for acao in dados_relatorio.acoes_imediatas[:3]
    ]
    acoes_formatadas = "\n".join(
        f"• Ação {i}: {acao}" for i, acao in enumerate(acoes_limpas, start=1)
    )

    report = (
        "1. RESUMO EXECUTIVO E QUALIDADE DOS DADOS\n"
        f"• {dados_relatorio.resumo_executivo_sintese}\n"
        f"• {dados_relatorio.resumo_executivo_higienizacao}\n\n"
        "2. ESTATÍSTICAS E OUTLIERS\n"
        f"• {dados_relatorio.estatisticas_destaques}\n"
        f"• {dados_relatorio.estatisticas_sugestao}\n\n"
        "3. PRINCIPAIS INDICADORES E COMPORTAMENTO TEMPORAL\n"
        f"• {dados_relatorio.indicadores_destaques}\n"
        f"• {dados_relatorio.indicadores_sugestao}\n\n"
        "4. DECISÕES RECOMENDADAS (AÇÃO IMEDIATA)\n"
        f"{acoes_formatadas}"
    ).strip()

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = DOCS_DIR / "relatorio.txt"
    with open(report_path, "w", encoding="utf-8") as report_file:
        report_file.write(report)

    print(f"Relatório criado com sucesso em: {report_path}")
    return report
