
import json
import os
import re
import unicodedata
from datetime import date, datetime
from decimal import Decimal

import pandas as pd
from dotenv import load_dotenv
from openrouter import OpenRouter

from src.metricas import (
    ticket_medio,
    taxa_cancelamento,
    pedidos_concluidos,
    receita_por_mes,
    produtos_vendidos,
    total_pedidos,
    receita_total,
    clientes_unicos,

    # Análise por categoria
    receita_por_categoria,
    quantidade_por_categoria,

    # Análise geográfica
    vendas_por_cidade,
    ticket_medio_por_cidade,
    clientes_por_cidade,

    # Análise de produtos
    vendas_por_produto,
    produtos_menos_vendidos,

    # Análise de clientes
    compras_por_cliente,
    clientes_recorrentes,
    gasto_medio_por_cliente,
    frequencia_media_compra,
)


DEFAULT_MODEL = "openrouter/free"


# ==========================================
# CONTEXTO DOS DADOS
# ==========================================

def build_data_context(df: pd.DataFrame) -> dict[str, object]:
    """Calcula os indicadores que serão enviados para a IA."""

    return {
        # Indicadores gerais
        "indicadores_gerais": {
            "pedidos_concluidos": len(pedidos_concluidos(df)),
            "receita_total": receita_total(df),
            "total_pedidos": total_pedidos(df),
            "produtos_vendidos": produtos_vendidos(df),
            "clientes_unicos": clientes_unicos(df),
            "ticket_medio": ticket_medio(df),
            "taxa_cancelamento": taxa_cancelamento(df),
            "receita_por_mes": receita_por_mes(df).to_dict(
                orient="records"
            ),
        },

        # Análise por categoria
        "analise_categoria": {
            "receita_por_categoria": receita_por_categoria(df).to_dict(
                orient="records"
            ),
            "quantidade_por_categoria": quantidade_por_categoria(df).to_dict(
                orient="records"
            ),
        },

        # Análise geográfica
        "analise_geografica": {
            "vendas_por_cidade": vendas_por_cidade(df).to_dict(
                orient="records"
            ),
            "ticket_medio_por_cidade": ticket_medio_por_cidade(df).to_dict(
                orient="records"
            ),
            "clientes_por_cidade": clientes_por_cidade(df).to_dict(
                orient="records"
            ),
        },

        # Análise de produtos
        "analise_produtos": {
            "produtos_mais_vendidos": vendas_por_produto(df).head(10).to_dict(
                orient="records"
            ),
            "produtos_menos_vendidos": produtos_menos_vendidos(df).head(10).to_dict(
                orient="records"
            ),
        },

        # Análise de clientes
        "analise_clientes": {
            "clientes_recorrentes": clientes_recorrentes(df),
            "gasto_medio_por_cliente": gasto_medio_por_cliente(df),
            "frequencia_media_compra": frequencia_media_compra(df),
            "ranking_clientes": compras_por_cliente(df).head(10).to_dict(
                orient="records"
            ),
        },
    }


# ==========================================
# NORMALIZAÇÃO DE PERGUNTAS
# ==========================================

def normalizar_pergunta(question: str) -> str:
    """Remove acentos e padroniza o texto da pergunta."""

    return (
        unicodedata.normalize("NFKD", question.lower())
        .encode("ascii", "ignore")
        .decode("ascii")
    )


# ==========================================
# FORMATAÇÃO MONETÁRIA
# ==========================================

def formatar_moeda(valor: float) -> str:
    """Formata valores monetários no padrão brasileiro."""

    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


# ==========================================
# RESPOSTAS DIRETAS SOBRE PRODUTOS
# ==========================================

def responder_ranking_produtos(
    question: str,
    df: pd.DataFrame
) -> str | None:
    """Responde perguntas sobre produtos mais e menos vendidos."""

    pergunta = normalizar_pergunta(question)

    if "produto" not in pergunta:
        return None

    termos_menos_vendidos = [
        "menos vendido",
        "menos vendidos",
        "menor venda",
        "menores vendas",
        "menos vendeu",
    ]

    termos_mais_vendidos = [
        "mais vendido",
        "mais vendidos",
        "maior venda",
        "maiores vendas",
        "mais vendeu",
        "top produto",
        "ranking de produto",
        "ranking dos produtos",
        "ranking de produtos",
    ]

    # Identifica o tipo de análise
    if any(termo in pergunta for termo in termos_menos_vendidos):
        dados = produtos_menos_vendidos(df)
        titulo_singular = "Produto menos vendido"
        titulo_plural = "Produtos menos vendidos"

    elif any(termo in pergunta for termo in termos_mais_vendidos):
        dados = vendas_por_produto(df)
        titulo_singular = "Produto mais vendido"
        titulo_plural = "Produtos mais vendidos"

    else:
        return None

    if dados.empty:
        return "Não existem dados de produtos para apresentar."

    # Identifica perguntas que solicitam somente um produto
    pergunta_individual = (
        bool(re.search(r"\bqual\b", pergunta))
        or bool(re.search(r"\bo produto\b", pergunta))
    ) and not bool(re.search(r"\bquais\b", pergunta))

    # Pergunta individual: retorna somente o primeiro produto
    if pergunta_individual:
        dados = dados.head(1)

        produto = dados.iloc[0]

        return (
            f"**{titulo_singular}: {produto['produto']}**\n\n"
            f"- Quantidade vendida: {int(produto['quantidade'])}\n"
            f"- Receita: {formatar_moeda(float(produto['receita']))}"
        )

    # Identifica a quantidade solicitada no ranking
    resultado = re.search(
        r"\btop\s*(\d+)\b",
        pergunta
    )

    limite = int(resultado.group(1)) if resultado else 5

    # Evita rankings excessivamente grandes
    limite = max(1, min(limite, 10))

    dados = dados.head(limite)

    linhas = [
        f"**Ranking: {titulo_plural} (Top {len(dados)})**\n"
    ]

    for posicao, (_, produto) in enumerate(
        dados.iterrows(),
        start=1
    ):
        receita_formatada = formatar_moeda(
            float(produto["receita"])
        )

        linhas.append(
            f"{posicao}. **{produto['produto']}**\n"
            f"   - Quantidade vendida: {int(produto['quantidade'])}\n"
            f"   - Receita: {receita_formatada}"
        )

    return "\n\n".join(linhas)


# ==========================================
# PROMPT DA IA
# ==========================================

def build_prompt(
    question: str,
    data_context: dict[str, object]
) -> str:
    """Monta as instruções e os dados para a IA."""

    data = json.dumps(
        data_context,
        ensure_ascii=False,
        default=_json_default,
    )

    return f"""
Você é um assistente especializado em análise de dados de vendas.

Responda sempre em português brasileiro.
Seja claro, objetivo e didático.
Utilize exclusivamente os dados fornecidos.
Não invente números, nomes, cidades ou informações.
Quando apresentar valores monetários, utilize R$.
Explique brevemente os resultados quando necessário.

Você pode responder perguntas sobre:

1. Indicadores gerais de vendas.
2. Desempenho por categoria.
3. Análise geográfica por cidade.
4. Desempenho de produtos.
5. Comportamento e recorrência de clientes.

IMPORTANTE:
- Não confunda receita com lucro.
- Não afirme qual estado gerou mais receita, pois a base não possui coluna de estado.
- Não calcule lucro, pois a base não possui custos ou margens.
- Para produtos, considere quantidade e receita como indicadores distintos.
- Para frequência média, considere a média de pedidos por cliente.
- Se os dados não forem suficientes, explique a limitação.
- Os rankings de produtos e clientes apresentados estão limitados aos dez primeiros resultados.
- Quando perguntarem pelos produtos mais vendidos, utilize
  exclusivamente os dados de produtos_mais_vendidos.
- Quando perguntarem pelos produtos menos vendidos, utilize
  exclusivamente os dados de produtos_menos_vendidos.
- Não confunda quantidade vendida com faturamento.
- Organize rankings em listas numeradas quando apropriado.

Pergunta do usuário:
{question}

Dados calculados:
{data}
"""


# ==========================================
# CONSULTA AO OPENROUTER
# ==========================================

def ask_openrouter(question: str, df: pd.DataFrame) -> str:
    """Processa perguntas e consulta o OpenRouter quando necessário."""

    # Verifica primeiro se a pergunta é sobre ranking de produtos
    resposta_produtos = responder_ranking_produtos(question, df)

    if resposta_produtos is not None:
        return resposta_produtos

    load_dotenv()

    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        return (
            "A chave da API não foi encontrada. "
            "Verifique a variável OPENROUTER_API_KEY no arquivo .env."
        )

    model = os.getenv("OPENROUTER_MODEL", DEFAULT_MODEL)

    try:
        data_context = build_data_context(df)
        prompt = build_prompt(question, data_context)

        with OpenRouter(api_key=api_key) as client:
            response = client.chat.send(
                model=model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Você é um assistente especializado "
                            "em análise de dados de vendas. "
                            "Responda sempre em português brasileiro."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    },
                ],
                stream=False,
                temperature=0.3,
                max_tokens=1200,
            )

        choices = getattr(response, "choices", None)

        if not choices:
            print("Resposta sem choices:", repr(response))

            return (
                "O modelo não retornou uma resposta. "
                "Tente novamente em instantes."
            )

        message = getattr(choices[0], "message", None)

        if message is None:
            print("Mensagem não encontrada:", repr(response))

            return "Não foi possível interpretar a resposta do modelo."

        content = getattr(message, "content", None)

        # Resposta textual convencional
        if isinstance(content, str) and content.strip():
            return content.strip()

        # Resposta em blocos de texto
        if isinstance(content, list):
            textos = []

            for item in content:
                if isinstance(item, str):
                    textos.append(item)

                elif isinstance(item, dict):
                    if item.get("type") == "text":
                        textos.append(item.get("text", ""))

                else:
                    texto = getattr(item, "text", None)

                    if texto:
                        textos.append(texto)

            resultado = "\n".join(
                texto for texto in textos
                if isinstance(texto, str) and texto.strip()
            )

            if resultado:
                return resultado.strip()

        # Diagnóstico de respostas inesperadas
        print("Conteúdo retornado:", repr(content))
        print("Resposta completa:", repr(response))
        print(
            "Finish reason:",
            getattr(choices[0], "finish_reason", None)
        )

        return (
            "O modelo não retornou uma resposta textual válida. "
            "Verifique o terminal para consultar o diagnóstico."
        )

    except Exception as exc:
        print(f"Erro na comunicação com OpenRouter: {exc}")

        return (
            "Não foi possível consultar a IA no momento. "
            "Verifique sua conexão e tente novamente."
        )


# ==========================================
# CONVERSÃO DE DADOS PARA JSON
# ==========================================

def _json_default(value: object) -> object:
    """Converte tipos especiais do Python e Pandas para JSON."""

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, (pd.Timestamp, pd.Period)):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if value is pd.NA or value is pd.NaT:
        return None

    raise TypeError(
        f"Tipo não suportado para conversão JSON: {type(value).__name__}"
    )
