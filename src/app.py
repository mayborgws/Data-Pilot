from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from plotly.subplots import make_subplots

from src.LLM import ask_openrouter
from src.metricas import (
    clientes_unicos,
    produtos_vendidos,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    total_pedidos,
)


# ==========================================
# CONFIGURAÇÕES VISUAIS
# ==========================================

CORES = [
    "#D83D70",
    "#8B294C",
    "#751B2B",
    "#EA8AAA",
    "#B64A70",
    "#573040",
    "#A85B78",
]

ALTURA_CARDS_VISAO_GERAL = 445


def carregar_estilos():
    caminho_css = Path(__file__).resolve().parent.parent / "estilo.css"

    if caminho_css.exists():
        with open(caminho_css, encoding="utf-8") as arquivo:
            css = arquivo.read()

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True,
        )


# ==========================================
# CARREGAMENTO DOS DADOS
# ==========================================

@st.cache_data
def load_data():
    df = pd.read_csv(
        "data_processed/sales_clean.csv",
        sep=";",
        decimal=",",
    )

    for coluna in ["categoria", "produto", "cidade", "mes", "status"]:
        if coluna in df.columns:
            df[coluna] = df[coluna].astype("string").str.strip()

    if "status" in df.columns:
        df["status"] = df["status"].str.lower()

    for coluna, padrao in [
        ("receita", 0.0),
        ("quantidade", 0.0),
    ]:
        if coluna in df.columns:
            df[coluna] = pd.to_numeric(
                df[coluna],
                errors="coerce",
            ).fillna(padrao)
        else:
            df[coluna] = padrao

    return df


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def formatar_moeda(valor):
    return (
        f"R$ {valor:,.0f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def formatar_moeda_com_centavos(valor):
    return (
        f"R$ {valor:,.2f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def formatar_numero(valor):
    return (
        f"{valor:,.0f}"
        .replace(",", "X")
        .replace(".", ",")
        .replace("X", ".")
    )


def ordenar_meses(valores):
    ordem_meses = {
        "janeiro": 1, "jan": 1,
        "fevereiro": 2, "fev": 2,
        "março": 3, "marco": 3, "mar": 3,
        "abril": 4, "abr": 4,
        "maio": 5, "mai": 5,
        "junho": 6, "jun": 6,
        "julho": 7, "jul": 7,
        "agosto": 8, "ago": 8,
        "setembro": 9, "set": 9,
        "outubro": 10, "out": 10,
        "novembro": 11, "nov": 11,
        "dezembro": 12, "dez": 12,
    }

    def chave(valor):
        texto = str(valor).strip().lower()

        if texto in ordem_meses:
            return (0, ordem_meses[texto], texto)

        try:
            data = pd.to_datetime(
                texto,
                errors="raise",
                dayfirst=True,
            )
            return (1, data.year, data.month, data.day)

        except (ValueError, TypeError):
            try:
                return (2, float(texto))
            except ValueError:
                return (3, texto)

    return sorted(valores, key=chave)


def formatar_grafico(fig, altura=350):
    fig.update_layout(
        height=altura,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={
            "family": "Arial",
            "color": "#B9AAB1",
            "size": 12,
        },
        margin={
            "l": 15,
            "r": 15,
            "t": 20,
            "b": 15,
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": -0.15,
            "xanchor": "center",
            "x": 0.5,
        },
    )

    return fig


# ==========================================
# BARRA LATERAL
# ==========================================

def sidebar():
    paginas = {
        "Visão geral": "space_dashboard",
        "Vendas": "monitoring",
        "Produtos": "inventory_2",
        "Assistente IA": "smart_toy",
    }

    with st.sidebar:
        st.markdown(
            """
            <div class="brand-block">
                <div class="brand-symbol" aria-label="Data Pilot">
                    <svg viewBox="0 0 48 48" role="img" aria-hidden="true">
                        <path d="M8 37V25h7v12H8Zm13 0V16h7v21h-7Zm13 0V9h7v28h-7Z"
                              fill="none" stroke="currentColor" stroke-width="3"
                              stroke-linejoin="round"/>
                        <path d="m9 19 11-7 8 4 11-9" fill="none"
                              stroke="currentColor" stroke-width="3"
                              stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                </div>
                <div class="brand-name">Data<span>Pilot</span></div>
                <div class="brand-description">INTELLIGENCE PLATFORM</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="sidebar-section-title">NAVEGAÇÃO</div>',
            unsafe_allow_html=True,
        )

        if "pagina_atual" not in st.session_state:
            st.session_state.pagina_atual = "Visão geral"

        for nome, icone in paginas.items():
            selecionada = st.session_state.pagina_atual == nome

            if st.button(
                nome,
                key=f"nav_{nome}",
                icon=f":material/{icone}:",
                type="primary" if selecionada else "secondary",
                use_container_width=True,
            ):
                st.session_state.pagina_atual = nome
                st.rerun()

        st.divider()

        st.markdown("◈ **DATA PILOT**")
        st.caption("Explore seus dados com inteligência.")
        st.caption("DATA PILOT V1.0.0")

        st.markdown("---")
        st.caption("Desenvolvido por Mayara Borges · © 2026")

    return st.session_state.pagina_atual


# ==========================================
# CABEÇALHO DO DASHBOARD
# ==========================================

def cabecalho_dashboard():
    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        with st.container(gap="xxsmall"):
            st.title(":red[Data] Pilot", anchor=False)

            st.caption(
                "Acompanhe seus resultados e descubra oportunidades nos dados."
            )

        st.badge(
            "Painel de vendas",
            icon=":material/analytics:",
            color="red",
        )


# ==========================================
# INDICADORES PRINCIPAIS
# ==========================================

def indicadores_principais(df):
    receita = receita_total(df)
    pedidos = total_pedidos(df)
    ticket = ticket_medio(df)
    quantidade = produtos_vendidos(df)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            ":material/payments: Faturamento",
            formatar_moeda(receita),
            border=True,
        )

    with col2:
        st.metric(
            ":material/shopping_cart: Pedidos",
            formatar_numero(pedidos),
            border=True,
        )

    with col3:
        st.metric(
            ":material/receipt_long: Ticket médio",
            formatar_moeda(ticket),
            border=True,
        )

    with col4:
        st.metric(
            ":material/inventory_2: Produtos vendidos",
            formatar_numero(quantidade),
            border=True,
        )


# ==========================================
# GRÁFICO DE FATURAMENTO MENSAL
# ==========================================

def grafico_faturamento_mensal(df):
    validos = df[df["status"] == "concluido"].copy()

    mensal = (
        validos.groupby("mes", as_index=False)["receita"]
        .sum()
    )

    ordem = ordenar_meses(mensal["mes"].dropna().unique())

    mensal["mes"] = mensal["mes"].astype(str)

    ordem_texto = [str(item) for item in ordem]

    mensal["ordem"] = mensal["mes"].apply(
        lambda item: (
            ordem_texto.index(item)
            if item in ordem_texto
            else len(ordem_texto)
        )
    )

    mensal = mensal.sort_values("ordem")

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=mensal["mes"],
            y=mensal["receita"],
            name="Faturamento",
            marker_color="#8B294C",
            opacity=0.85,
            hovertemplate=(
                "%{x}<br>"
                "Faturamento: R$ %{y:,.0f}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=mensal["mes"],
            y=mensal["receita"],
            name="Tendência",
            mode="lines+markers",
            line={
                "color": "#EA8AAA",
                "width": 2,
            },
            marker={
                "size": 6,
                "color": "#EA8AAA",
            },
            hoverinfo="skip",
        )
    )

    fig.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        hovermode="x unified",
        showlegend=False,
    )

    fig.update_yaxes(
        tickprefix="R$ ",
        tickformat=",.0f",
        separatethousands=True,
        gridcolor="rgba(255,255,255,0.07)",
        zeroline=False,
    )

    fig.update_xaxes(showgrid=False)

    fig = formatar_grafico(fig, 350)

    with st.container(border=True):
        st.subheader(":material/bar_chart: Faturamento mensal")

        if mensal.empty:
            st.info("Não existem dados para exibir.")
        else:
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ==========================================
# GRÁFICO DE RECEITA POR CATEGORIA
# PARA A PÁGINA VENDAS
# ==========================================

def grafico_categorias(df):
    validos = df[df["status"] == "concluido"].copy()

    dados = (
        validos.groupby("categoria", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=True)
    )

    fig = px.bar(
        dados,
        x="receita",
        y="categoria",
        orientation="h",
        text_auto=False,
        color_discrete_sequence=["#D83D70"],
    )

    fig.update_traces(
        hovertemplate=(
            "%{y}<br>"
            "Faturamento: R$ %{x:,.2f}"
            "<extra></extra>"
        )
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title=None,
        yaxis_title=None,
        margin={
            "l": 12,
            "r": 25,
            "t": 15,
            "b": 15,
        },
    )

    fig.update_xaxes(
        tickprefix="R$ ",
        tickformat=",.0f",
        gridcolor="rgba(255,255,255,0.07)",
        zeroline=False,
    )

    fig.update_yaxes(
        showgrid=False,
        automargin=True,
    )

    fig = formatar_grafico(
        fig,
        max(330, 55 * len(dados)),
    )

    with st.container(border=True):
        st.subheader(":material/category: Faturamento por categoria")

        if dados.empty:
            st.info("Não existem dados para exibir.")
        else:
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ==========================================
# MAPA DE FATURAMENTO POR CIDADE
# PARA A PÁGINA VENDAS
# ==========================================

def grafico_cidades(df):
    validos = df[df["status"] == "concluido"].copy()

    dados = validos.groupby("cidade", as_index=False).agg(
        receita=("receita", "sum"),
        pedidos=("pedido_id", "nunique"),
    )

    coordenadas = {
        "Manaus": (-3.1190, -60.0217),
        "Fortaleza": (-3.7319, -38.5267),
        "Recife": (-8.0476, -34.8770),
        "Salvador": (-12.9777, -38.5016),
        "Brasília": (-15.7939, -47.8828),
        "Goiânia": (-16.6869, -49.2648),
        "Belo Horizonte": (-19.9167, -43.9345),
        "Rio de Janeiro": (-22.9068, -43.1729),
        "São Paulo": (-23.5505, -46.6333),
        "Curitiba": (-25.4284, -49.2733),
        "Florianópolis": (-27.5949, -48.5482),
        "Porto Alegre": (-30.0346, -51.2177),
    }

    dados["latitude"] = dados["cidade"].map(
        lambda c: coordenadas.get(c, (None, None))[0]
    )

    dados["longitude"] = dados["cidade"].map(
        lambda c: coordenadas.get(c, (None, None))[1]
    )

    dados = dados.dropna(
        subset=["latitude", "longitude"]
    )

    fig = go.Figure()

    if not dados.empty:
        receita_maxima = max(
            dados["receita"].max(),
            1.0,
        )

        tamanhos = (
            10
            + (
                dados["receita"].clip(lower=0).pow(0.5)
                / (receita_maxima ** 0.5)
            ) * 24
        )

        fig.add_trace(
            go.Scattergeo(
                lat=dados["latitude"],
                lon=dados["longitude"],
                text=dados["cidade"],
                customdata=dados[
                    ["receita", "pedidos"]
                ].to_numpy(),
                mode="markers",
                marker={
                    "size": tamanhos,
                    "color": dados["receita"],
                    "colorscale": [
                        [0, "#573040"],
                        [0.5, "#B64A70"],
                        [1, "#EA8AAA"],
                    ],
                    "showscale": False,
                    "opacity": 0.9,
                    "line": {
                        "color": "#F5DCE5",
                        "width": 1,
                    },
                },
                hovertemplate=(
                    "%{text}<br>"
                    "Faturamento: R$ %{customdata[0]:,.2f}<br>"
                    "Pedidos: %{customdata[1]}"
                    "<extra></extra>"
                ),
            )
        )

    fig.update_geos(
        scope="south america",
        center={
            "lat": -16,
            "lon": -52,
        },
        projection={
            "type": "mercator",
            "scale": 2.7,
        },
        showland=True,
        landcolor="#211820",
        showocean=True,
        oceancolor="#151016",
        showcountries=True,
        countrycolor="rgba(255,255,255,0.20)",
        showcoastlines=True,
        coastlinecolor="rgba(255,255,255,0.25)",
        showframe=False,
        bgcolor="rgba(0,0,0,0)",
    )

    fig.update_layout(
        margin={
            "l": 0,
            "r": 0,
            "t": 0,
            "b": 0,
        }
    )

    fig = formatar_grafico(fig, 380)

    with st.container(border=True):
        st.subheader(":material/location_city: Faturamento por cidade")

        st.caption(
            "O tamanho dos marcadores representa o faturamento "
            "das vendas concluídas."
        )

        if dados.empty:
            st.info("Não existem dados geográficos para exibir.")
        else:
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ==========================================
# GRÁFICO DE NOVOS CLIENTES
# ==========================================

def grafico_clientes_novos(df):
    validos = df[df["status"] == "concluido"].copy()

    validos = validos.dropna(
        subset=["cliente_id", "data"]
    )

    validos["data_compra"] = pd.to_datetime(
        validos["data"],
        errors="coerce",
        dayfirst=True,
    )

    validos = validos.dropna(
        subset=["data_compra"]
    )

    with st.container(border=True):
        st.subheader(":material/person_add: Crescimento de novos clientes")

        if validos.empty:
            st.info(
                "Não existem dados suficientes para analisar "
                "a entrada de novos clientes."
            )
            return

        primeira_compra = validos.groupby(
            "cliente_id",
            as_index=False,
        ).agg(
            primeira_compra=("data_compra", "min")
        )

        primeira_compra["periodo"] = (
            primeira_compra["primeira_compra"]
            .dt.to_period("M")
            .astype(str)
        )

        novos_clientes = (
            primeira_compra.groupby("periodo", as_index=False)
            .agg(
                novos_clientes=("cliente_id", "nunique")
            )
            .sort_values("periodo")
        )

        novos_clientes["mes_label"] = pd.to_datetime(
            novos_clientes["periodo"] + "-01"
        ).dt.strftime("%b/%Y")

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=novos_clientes["mes_label"],
                y=novos_clientes["novos_clientes"],
                marker={
                    "color": "#8B294C",
                    "line": {
                        "color": "#EA8AAA",
                        "width": 1,
                    },
                },
                hovertemplate=(
                    "%{x}<br>"
                    "Novos clientes: %{y}"
                    "<extra></extra>"
                ),
            )
        )

        fig.update_layout(
            showlegend=False,
            xaxis_title=None,
            yaxis_title=None,
        )

        fig.update_xaxes(showgrid=False)

        fig.update_yaxes(
            tickformat=",.0f",
            gridcolor="rgba(255,255,255,0.07)",
            zeroline=False,
        )

        fig = formatar_grafico(fig, 330)

        st.caption(
            "Quantidade de clientes cuja primeira compra concluída "
            "ocorreu em cada mês."
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
        )


# ==========================================
# GRÁFICO TOP 5 PRODUTOS
# PARA A PÁGINA PRODUTOS
# ==========================================

def grafico_top_produtos(df):
    validos = df[df["status"] == "concluido"].copy()

    dados = (
        validos.groupby("produto")
        .agg(
            quantidade=("quantidade", "sum"),
            receita=("receita", "sum"),
        )
        .reset_index()
        .sort_values("quantidade", ascending=False)
        .head(5)
        .sort_values("quantidade", ascending=True)
    )

    fig = px.bar(
        dados,
        x="quantidade",
        y="produto",
        orientation="h",
        text="quantidade",
        color_discrete_sequence=["#B83B66"],
        hover_data={
            "quantidade": True,
            "receita": ":,.0f",
        },
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        hovertemplate=(
            "%{y}<br>"
            "Quantidade: %{x:,.0f}<br>"
            "Receita: R$ %{customdata[1]:,.0f}"
            "<extra></extra>"
        ),
    )

    fig.update_layout(
        xaxis_title=None,
        yaxis_title=None,
        showlegend=False,
    )

    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(255,255,255,0.07)",
        zeroline=False,
        tickformat=",.0f",
    )

    fig.update_yaxes(showgrid=False)

    fig = formatar_grafico(fig, 330)

    with st.container(border=True):
        st.subheader(":material/leaderboard: Top 5 produtos mais vendidos")

        if dados.empty:
            st.info("Não existem produtos para exibir.")
        else:
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ==========================================
# INDICADORES COMPLEMENTARES
# ==========================================

def indicadores_complementares(df):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            ":material/groups: Clientes únicos",
            formatar_numero(clientes_unicos(df)),
            border=True,
        )

    with col2:
        st.metric(
            ":material/cancel: Taxa de cancelamento",
            f"{taxa_cancelamento(df):.1f}%".replace(".", ","),
            border=True,
        )

    with col3:
        st.metric(
            ":material/category: Categorias analisadas",
            formatar_numero(df["categoria"].nunique()),
            border=True,
        )


# ==========================================
# VISÃO GERAL | FATURAMENTO POR CATEGORIA
# GRÁFICO DE PIZZA
# ==========================================

def grafico_categorias_visao_geral(
    df,
    altura_card=ALTURA_CARDS_VISAO_GERAL,
):
    validos = df[df["status"] == "concluido"].copy()

    dados = (
        validos.groupby("categoria", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
    )

    fig = px.pie(
        dados,
        names="categoria",
        values="receita",
        hole=0.58,
        color_discrete_sequence=CORES,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        textfont={
            "size": 12,
            "color": "#FFFFFF",
        },
        hovertemplate=(
            "%{label}<br>"
            "Faturamento: R$ %{value:,.2f}<br>"
            "Participação: %{percent}"
            "<extra></extra>"
        ),
        marker={
            "line": {
                "color": "#1D171C",
                "width": 2,
            }
        },
    )

    fig.update_layout(
        showlegend=True,
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": -0.22,
            "xanchor": "center",
            "x": 0.5,
            "font": {
                "size": 10,
            },
        },
        margin={
            "l": 15,
            "r": 15,
            "t": 10,
            "b": 48,
        },
    )

    fig = formatar_grafico(fig, 330)

    with st.container(
        border=True,
        height=altura_card,
    ):
        st.subheader(
            ":material/category: Faturamento por categoria",
            anchor=False,
        )

        if dados.empty:
            st.info("Não existem categorias para exibir.")
        else:
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False},
            )


# ==========================================
# VISÃO GERAL | RANKING DE PRODUTOS
# ==========================================

def tabela_top_produtos_visao_geral(
    df,
    altura_card=ALTURA_CARDS_VISAO_GERAL,
):
    validos = df[df["status"] == "concluido"].copy()

    dados = (
        validos.groupby("produto", as_index=False)["quantidade"]
        .sum()
        .sort_values("quantidade", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )

    with st.container(
        border=True,
        height=altura_card,
        key="top-5-ranking",
    ):
        st.subheader(
            ":material/trending_up: Top 5 Produtos",
            anchor=False,
        )

        if dados.empty:
            st.info("Não existem produtos para exibir.")
            return

        for idx, row in dados.iterrows():
            col_posicao, col_produto = st.columns(
                [0.12, 0.88],
                vertical_alignment="center",
            )

            with col_posicao:
                st.markdown(f"**{idx + 1}**")

            with col_produto:
                st.markdown(f"**{row['produto']}**")


# ==========================================
# VISÃO GERAL
# ==========================================

def visao_geral(df):
    cabecalho_dashboard()

    indicadores_principais(df)

    st.write("")

    grafico_faturamento_mensal(df)

    st.write("")

    col1, col2 = st.columns(
        2,
        gap="medium",
    )

    with col1:
        grafico_categorias_visao_geral(
            df,
            ALTURA_CARDS_VISAO_GERAL,
        )

    with col2:
        tabela_top_produtos_visao_geral(
            df,
            ALTURA_CARDS_VISAO_GERAL,
        )

    st.write("")

    st.subheader("Indicadores complementares")

    indicadores_complementares(df)


# ==========================================
# ANÁLISE DE VENDAS
# ==========================================

def pagina_vendas(df):
    st.title(
        ":material/monitoring: :red[Análise de vendas]",
        anchor=False,
    )

    st.caption(
        "Acompanhe o faturamento, o volume de pedidos "
        "e o comportamento das vendas."
    )

    validos = df.loc[
        df["status"] == "concluido"
    ].copy()

    if validos.empty:
        st.warning(
            "Não existem vendas concluídas na base de dados."
        )
        return

    receita = validos["receita"].sum()
    pedidos = validos["pedido_id"].nunique()
    unidades = validos["quantidade"].sum()

    ticket = receita / pedidos if pedidos else 0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Faturamento",
            formatar_moeda(receita),
            border=True,
        )

    with col2:
        st.metric(
            "Pedidos concluídos",
            formatar_numero(pedidos),
            border=True,
        )

    with col3:
        st.metric(
            "Ticket médio",
            formatar_moeda(ticket),
            border=True,
        )

    with col4:
        st.metric(
            "Unidades vendidas",
            formatar_numero(unidades),
            border=True,
        )

    datas = pd.to_datetime(
        validos["data"],
        errors="coerce",
        dayfirst=True,
    )

    base_mensal = validos.loc[
        datas.notna()
    ].copy()

    base_mensal["periodo"] = (
        datas.loc[datas.notna()]
        .dt.to_period("M")
        .astype(str)
    )

    mensal = (
        base_mensal.groupby("periodo", as_index=False)["receita"]
        .sum()
        .sort_values("periodo")
    )

    st.write("")

    st.subheader(
        ":material/trending_up: Evolução do faturamento"
    )

    st.caption(
        "Acompanhe o comportamento do faturamento ao longo dos meses."
    )

    if mensal.empty:
        st.info(
            "Não foi possível montar a evolução mensal. "
            "Verifique a coluna 'data' da base."
        )

    else:
        mensal["mes_label"] = pd.to_datetime(
            mensal["periodo"] + "-01"
        ).dt.strftime("%b/%Y")

        fig_mensal = go.Figure()

        fig_mensal.add_trace(
            go.Scatter(
                x=mensal["mes_label"],
                y=mensal["receita"],
                mode="lines+markers",
                name="Faturamento",
                line={
                    "color": "#A02E2A",
                    "width": 3,
                },
                marker={
                    "size": 8,
                },
                hovertemplate=(
                    "%{x}<br>"
                    "Faturamento: R$ %{y:,.2f}"
                    "<extra></extra>"
                ),
            )
        )

        fig_mensal.update_layout(
            height=420,
            margin={
                "l": 20,
                "r": 20,
                "t": 20,
                "b": 20,
            },
            xaxis_title=None,
            yaxis_title="Faturamento",
            hovermode="x unified",
        )

        st.plotly_chart(
            fig_mensal,
            use_container_width=True,
        )

    st.write("")

    col1, col2 = st.columns(
        2,
        gap="medium",
    )

    with col1:
        grafico_categorias(df)

    with col2:
        grafico_cidades(df)

    st.write("")

    grafico_clientes_novos(df)


# ==========================================
# ANÁLISE DE PRODUTOS
# ==========================================

def preparar_dados_produtos(df):
    vendas = df[df["status"] == "concluido"].copy()

    if vendas.empty:
        return vendas, pd.DataFrame(), pd.DataFrame()

    vendas["receita"] = pd.to_numeric(
        vendas["receita"],
        errors="coerce",
    ).fillna(0)

    vendas["quantidade"] = pd.to_numeric(
        vendas["quantidade"],
        errors="coerce",
    ).fillna(0)

    if "preco_unitario" in vendas.columns:
        vendas["preco_unitario"] = pd.to_numeric(
            vendas["preco_unitario"],
            errors="coerce",
        ).fillna(0)
    else:
        vendas["preco_unitario"] = 0

    vendas["data"] = pd.to_datetime(
        vendas["data"],
        errors="coerce",
        dayfirst=True,
    )

    vendas["produto"] = vendas["produto"].fillna(
        "Produto não identificado"
    )

    vendas["categoria"] = vendas["categoria"].fillna(
        "Categoria não identificada"
    )

    resumo = (
        vendas.groupby(
            ["produto", "categoria"],
            as_index=False,
        )
        .agg(
            unidades=("quantidade", "sum"),
            faturamento=("receita", "sum"),
            pedidos=("pedido_id", "nunique"),
        )
    )

    resumo["preco_medio"] = (
        resumo["faturamento"]
        / resumo["unidades"].replace(0, float("nan"))
    ).fillna(0)

    faturamento_total = resumo["faturamento"].sum()

    resumo["participacao"] = (
        resumo["faturamento"] / faturamento_total * 100
        if faturamento_total > 0
        else 0
    )

    resumo = resumo.sort_values(
        "faturamento",
        ascending=False,
    ).reset_index(drop=True)

    mensal = (
        vendas.dropna(subset=["data"])
        .assign(
            mes=lambda x: x["data"].dt.to_period("M").astype(str)
        )
        .groupby(
            ["mes", "categoria", "produto"],
            as_index=False,
        )
        .agg(
            faturamento=("receita", "sum"),
            unidades=("quantidade", "sum"),
        )
    )

    return vendas, resumo, mensal


# ==========================================
# INDICADORES DE DESTAQUE DOS PRODUTOS
# ==========================================

def indicadores_destaque_produtos(vendas):
    destaque = (
        vendas.groupby("produto", as_index=False)
        .agg(
            faturamento=("receita", "sum"),
            unidades=("quantidade", "sum"),
            pedidos=("pedido_id", "nunique"),
        )
    )

    if destaque.empty:
        st.info(
            "Não existem dados para identificar os produtos em destaque."
        )
        return

    maior_faturamento = destaque.loc[
        destaque["faturamento"].idxmax()
    ]

    mais_vendido = destaque.loc[
        destaque["unidades"].idxmax()
    ]

    mais_pedidos = destaque.loc[
        destaque["pedidos"].idxmax()
    ]

    col1, col2, col3 = st.columns(3, gap="medium")

    with col1:
        with st.container(border=True):
            st.caption("MAIOR FATURAMENTO")

            st.markdown(
                f"### {formatar_moeda_com_centavos(maior_faturamento['faturamento'])}"
            )

            st.markdown(
                f"**{maior_faturamento['produto']}**"
            )

            st.caption("Produto líder em receita")

    with col2:
        with st.container(border=True):
            st.caption("MAIS VENDIDO")

            st.markdown(
                f"### {formatar_numero(mais_vendido['unidades'])}"
            )

            st.markdown(
                f"**{mais_vendido['produto']}**"
            )

            st.caption("Unidades comercializadas")

    with col3:
        with st.container(border=True):
            st.caption("MAIS PEDIDOS")

            st.markdown(
                f"### {formatar_numero(mais_pedidos['pedidos'])}"
            )

            st.markdown(
                f"**{mais_pedidos['produto']}**"
            )

            st.caption("Pedidos com o produto")


# ==========================================
# DESEMPENHO DOS PRODUTOS
# BARRAS HORIZONTAIS - TOP N
# ==========================================

def grafico_ranking_produtos(resumo, top_n=10):
    dados = (
        resumo.groupby("produto", as_index=False)
        .agg(
            unidades=("unidades", "sum"),
            faturamento=("faturamento", "sum"),
        )
        .nlargest(top_n, "unidades")
        .sort_values("unidades", ascending=True)
    )

    fig = px.bar(
        dados,
        x="unidades",
        y="produto",
        orientation="h",
        text="unidades",
        color_discrete_sequence=["#D83D70"],
    )

    fig.update_traces(
        textposition="outside",
        texttemplate="%{x:,.0f}",
        cliponaxis=False,
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Unidades vendidas: %{x:,.0f}<br>"
            "Faturamento: R$ %{customdata[0]:,.2f}"
            "<extra></extra>"
        ),
        customdata=dados[["faturamento"]].to_numpy(),
    )

    fig.update_layout(
        height=390,
        margin=dict(
            l=15,
            r=45,
            t=20,
            b=20,
        ),
        xaxis_title="Unidades vendidas",
        yaxis_title=None,
        showlegend=False,
    )

    fig.update_xaxes(
        tickformat=",.0f",
        gridcolor="rgba(255,255,255,0.07)",
        zeroline=False,
    )

    fig.update_yaxes(
        showgrid=False,
        automargin=True,
    )

    return fig


# ==========================================
# FATURAMENTO X QUANTIDADE VENDIDA
# COLUNAS + LINHA - EVOLUÇÃO NO TEMPO
# ==========================================

def grafico_receita_quantidade(mensal):
    if mensal.empty:
        return None

    dados = (
        mensal.groupby("mes", as_index=False)
        .agg(
            faturamento=("faturamento", "sum"),
            unidades=("unidades", "sum"),
        )
        .sort_values("mes")
    )

    dados["mes_label"] = pd.to_datetime(
        dados["mes"] + "-01",
        errors="coerce",
    ).dt.strftime("%b/%Y")

    dados = dados.dropna(subset=["mes_label"])

    if dados.empty:
        return None

    fig = make_subplots(
        specs=[[{"secondary_y": True}]]
    )

    # Colunas: faturamento mensal
    fig.add_trace(
        go.Bar(
            x=dados["mes_label"],
            y=dados["faturamento"],
            name="Faturamento",
            marker_color="#8B294C",
            opacity=0.9,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Faturamento: R$ %{y:,.2f}"
                "<extra></extra>"
            ),
        ),
        secondary_y=False,
    )

    # Linha: quantidade vendida
    fig.add_trace(
        go.Scatter(
            x=dados["mes_label"],
            y=dados["unidades"],
            name="Quantidade vendida",
            mode="lines+markers",
            line=dict(
                color="#EA8AAA",
                width=3,
            ),
            marker=dict(
                size=8,
                color="#EA8AAA",
                line=dict(
                    color="#FFFFFF",
                    width=1,
                ),
            ),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Unidades vendidas: %{y:,.0f}"
                "<extra></extra>"
            ),
        ),
        secondary_y=True,
    )

    fig.update_layout(
        height=390,
        barmode="group",
        hovermode="x unified",
        margin=dict(
            l=15,
            r=25,
            t=35,
            b=65,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.25,
            xanchor="center",
            x=0.5,
        ),
    )

    fig.update_xaxes(
        title_text=None,
        showgrid=False,
        tickangle=-25,
    )

    fig.update_yaxes(
        title_text="Faturamento (R$)",
        tickprefix="R$ ",
        tickformat=",.0f",
        gridcolor="rgba(255,255,255,0.07)",
        zeroline=False,
        secondary_y=False,
    )

    fig.update_yaxes(
        title_text="Unidades vendidas",
        tickformat=",.0f",
        showgrid=False,
        zeroline=False,
        secondary_y=True,
    )

    return fig


# ==========================================
# EVOLUÇÃO DAS VENDAS POR PRODUTO
# BARRAS + LINHA DE FATURAMENTO TOTAL
# ==========================================

def grafico_evolucao_produtos(
    mensal,
    categorias_selecionadas,
):
    if mensal.empty:
        return None

    dados = mensal[
        mensal["categoria"].isin(categorias_selecionadas)
    ].copy()

    if dados.empty:
        return None

    dados_produtos = (
        dados.groupby(
            ["mes", "produto"],
            as_index=False,
        )
        .agg(
            faturamento=("faturamento", "sum")
        )
    )

    total_mensal = (
        dados.groupby("mes", as_index=False)
        .agg(
            faturamento_total=("faturamento", "sum")
        )
        .sort_values("mes")
    )

    top_produtos = (
        dados_produtos.groupby("produto")["faturamento"]
        .sum()
        .nlargest(10)
        .index.tolist()
    )

    dados_produtos = dados_produtos[
        dados_produtos["produto"].isin(top_produtos)
    ].copy()

    dados_produtos = dados_produtos.sort_values("mes")

    fig = go.Figure()

    for indice, produto in enumerate(top_produtos):
        produto_dados = dados_produtos[
            dados_produtos["produto"] == produto
        ]

        fig.add_trace(
            go.Bar(
                x=produto_dados["mes"],
                y=produto_dados["faturamento"],
                name=produto,
                marker_color=CORES[indice % len(CORES)],
                hovertemplate=(
                    f"<b>{produto}</b><br>"
                    "Mês: %{x}<br>"
                    "Faturamento: R$ %{y:,.2f}"
                    "<extra></extra>"
                ),
            )
        )

    fig.add_trace(
        go.Scatter(
            x=total_mensal["mes"],
            y=total_mensal["faturamento_total"],
            name="Faturamento total",
            mode="lines+markers",
            line=dict(
                color="#FFFFFF",
                width=3,
            ),
            marker=dict(
                size=8,
                color="#FFFFFF",
                line=dict(
                    color="#D83D70",
                    width=2,
                ),
            ),
            hovertemplate=(
                "<b>Faturamento total</b><br>"
                "Mês: %{x}<br>"
                "Total: R$ %{y:,.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        barmode="group",
        height=520,
        margin=dict(
            l=15,
            r=15,
            t=25,
            b=145,
        ),
        xaxis_title=None,
        hovermode="x unified",
        legend=dict(
            title="Produtos e faturamento total",
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="left",
            x=0,
            font=dict(size=10),
            traceorder="normal",
            entrywidth=145,
            entrywidthmode="pixels",
        ),
    )

    fig.update_xaxes(
        tickangle=-35,
        showgrid=False,
    )

    fig.update_yaxes(
        title_text="Faturamento (R$)",
        tickprefix="R$ ",
        tickformat=",.0f",
        gridcolor="rgba(255,255,255,0.07)",
        zeroline=False,
    )

    return fig


# ==========================================
# PARTICIPAÇÃO NO FATURAMENTO
# GRÁFICO DE PIZZA
# ==========================================

def grafico_participacao_produtos(
    resumo,
    categorias_selecionadas,
):
    dados_filtrados = resumo[
        resumo["categoria"].isin(categorias_selecionadas)
    ].copy()

    dados = (
        dados_filtrados.groupby("produto", as_index=False)
        .agg(
            faturamento=("faturamento", "sum")
        )
    )

    dados = dados[
        dados["faturamento"] > 0
    ].sort_values(
        "faturamento",
        ascending=False,
    )

    if dados.empty:
        return None

    if len(dados) > 8:
        principais = dados.head(8).copy()

        demais = pd.DataFrame([
            {
                "produto": "Demais produtos",
                "faturamento": dados.iloc[8:]["faturamento"].sum(),
            }
        ])

        dados = pd.concat(
            [principais, demais],
            ignore_index=True,
        )

    fig = px.pie(
        dados,
        names="produto",
        values="faturamento",
        hole=0.48,
        color_discrete_sequence=CORES,
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        textfont=dict(
            size=12,
            color="#FFFFFF",
        ),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Faturamento: R$ %{value:,.2f}<br>"
            "Participação: %{percent}"
            "<extra></extra>"
        ),
        marker=dict(
            line=dict(
                color="#1D171C",
                width=2,
            )
        ),
    )

    fig.update_layout(
        height=430,
        margin=dict(
            l=10,
            r=10,
            t=10,
            b=65,
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.18,
            xanchor="center",
            x=0.5,
            font=dict(size=10),
        ),
    )

    return fig


# ==========================================
# PÁGINA DE PRODUTOS
# ==========================================

def pagina_produtos(df):
    st.title("Análise de Produtos")

    st.caption(
        "Desempenho comercial, volume de vendas e participação "
        "dos produtos no faturamento."
    )

    vendas, resumo, mensal = preparar_dados_produtos(df)

    if vendas.empty or resumo.empty:
        st.info("Não existem vendas concluídas para analisar.")
        return

    # ==========================================
    # INDICADORES PRINCIPAIS
    # ==========================================

    total_produtos = resumo["produto"].nunique()
    total_unidades = resumo["unidades"].sum()
    faturamento = resumo["faturamento"].sum()

    preco_medio = (
        faturamento / total_unidades
        if total_unidades > 0
        else 0
    )

    total_categorias = resumo["categoria"].nunique()

    st.subheader("Indicadores de desempenho")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Produtos",
        formatar_numero(total_produtos),
    )

    col2.metric(
        "Unidades vendidas",
        formatar_numero(total_unidades),
    )


    col3.metric(
        "Preço médio por unidade",
        formatar_moeda_com_centavos(preco_medio),
    )

    col4.metric(
        "Categorias",
        formatar_numero(total_categorias),
    )

    st.divider()

    # ==========================================
    # DESEMPENHO DOS PRODUTOS
    # ==========================================

    st.subheader("Desempenho dos produtos")

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            st.markdown("**Top produtos mais vendidos**")

            st.caption(
                "Ranking por quantidade de unidades."
            )

            top_n = st.selectbox(
                "Quantidade de produtos",
                options=[5, 10, 15, 20],
                index=1,
                key="top_n_produtos",
            )

            st.plotly_chart(
                grafico_ranking_produtos(
                    resumo,
                    top_n=top_n,
                ),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with col2:
        with st.container(border=True):
            st.markdown("**Faturamento x quantidade vendida**")

            st.caption(
                "Evolução mensal do faturamento e das unidades vendidas."
            )

            fig_comparativo = grafico_receita_quantidade(mensal)

            if fig_comparativo is not None:
                st.plotly_chart(
                    fig_comparativo,
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
            else:
                st.info(
                    "Não existem dados mensais suficientes para exibir."
                )

    st.divider()

    # ==========================================
    # EVOLUÇÃO DAS VENDAS POR PRODUTO
    # ==========================================

    st.subheader("Evolução das vendas por produto")

    st.caption(
        "Compare o faturamento mensal dos produtos e acompanhe "
        "a tendência geral das categorias selecionadas."
    )

    categorias_disponiveis = sorted(
        mensal["categoria"].dropna().unique().tolist()
    )

    categorias_evolucao = st.multiselect(
        "Filtrar por categoria",
        options=categorias_disponiveis,
        default=categorias_disponiveis,
        key="filtro_categorias_evolucao",
    )

    with st.container(border=True):
        if not categorias_evolucao:
            st.info(
                "Selecione pelo menos uma categoria para visualizar "
                "a evolução das vendas."
            )
        else:
            fig_evolucao = grafico_evolucao_produtos(
                mensal,
                categorias_evolucao,
            )

            if fig_evolucao is not None:
                st.plotly_chart(
                    fig_evolucao,
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
            else:
                st.info(
                    "Não existem dados para as categorias selecionadas."
                )

    st.divider()

    # ==========================================
    # PARTICIPAÇÃO NO FATURAMENTO
    # ==========================================

    st.subheader("Participação no faturamento")

    st.caption(
        "Distribuição da receita entre os produtos."
    )

    categorias_pizza = st.multiselect(
        "Filtrar categorias da distribuição",
        options=categorias_disponiveis,
        default=categorias_disponiveis,
        key="filtro_categorias_pizza",
    )

    with st.container(border=True):
        if not categorias_pizza:
            st.info(
                "Selecione pelo menos uma categoria para visualizar "
                "a distribuição do faturamento."
            )
        else:
            fig_participacao = grafico_participacao_produtos(
                resumo,
                categorias_pizza,
            )

            if fig_participacao is not None:
                st.plotly_chart(
                    fig_participacao,
                    use_container_width=True,
                    config={"displayModeBar": False},
                )
            else:
                st.info(
                    "Não há faturamento positivo para apresentar "
                    "nas categorias selecionadas."
                )

    st.divider()

    # ==========================================
    # DESEMPENHO DETALHADO
    # ==========================================

    st.subheader("Desempenho detalhado")

    st.caption(
        "Indicadores consolidados de cada produto comercializado."
    )

    st.markdown("#### Indicadores de destaque")

    indicadores_destaque_produtos(vendas)

    st.write("")

    tabela = resumo[
        [
            "produto",
            "categoria",
            "unidades",
            "pedidos",
            "faturamento",
            "preco_medio",
            "participacao",
        ]
    ].copy()

    tabela.columns = [
        "Produto",
        "Categoria",
        "Unidades vendidas",
        "Pedidos",
        "Faturamento",
        "Preço médio",
        "Participação",
    ]

    tabela = tabela.sort_values(
        "Faturamento",
        ascending=False,
    )

    st.dataframe(
        tabela,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Unidades vendidas": st.column_config.NumberColumn(
                format="%.0f"
            ),
            "Pedidos": st.column_config.NumberColumn(
                format="%d"
            ),
            "Faturamento": st.column_config.NumberColumn(
                format="R$ %.2f"
            ),
            "Preço médio": st.column_config.NumberColumn(
                format="R$ %.2f"
            ),
            "Participação": st.column_config.NumberColumn(
                format="%.1f%%"
            ),
        },
    )


# ==========================================
# ASSISTENTE DE IA
# ==========================================

def data_chat(df):
    st.title(
        ":material/smart_toy: :red[Assistente IA]",
        anchor=False,
    )

    st.caption(
        "Faça perguntas e obtenha insights sobre seus dados."
    )

    if "data_chat_messages" not in st.session_state:
        st.session_state.data_chat_messages = []

    for message in st.session_state.data_chat_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    pergunta = st.chat_input(
        "Faça uma pergunta sobre os dados de vendas"
    )

    if pergunta:
        st.session_state.data_chat_messages.append(
            {
                "role": "user",
                "content": pergunta,
            }
        )

        with st.chat_message("user"):
            st.write(pergunta)

        with st.chat_message("assistant"):
            with st.spinner("Analisando os dados..."):
                try:
                    resposta = ask_openrouter(
                        pergunta,
                        df,
                    )

                    st.write(resposta)

                except Exception as erro:
                    resposta = (
                        "Não foi possível obter uma resposta "
                        "do assistente de IA. "
                        f"Detalhes: {erro}"
                    )

                    st.error(resposta)

        st.session_state.data_chat_messages.append(
            {
                "role": "assistant",
                "content": resposta,
            }
        )


# ==========================================
# EXECUÇÃO PRINCIPAL
# ==========================================

def main():
    st.set_page_config(
        page_title="Data Pilot",
        page_icon=":material/analytics:",
        layout="wide",
    )

    carregar_estilos()

    df = load_data()

    pagina = sidebar()

    if pagina == "Visão geral":
        visao_geral(df)

    elif pagina == "Vendas":
        pagina_vendas(df)

    elif pagina == "Produtos":
        pagina_produtos(df)

    elif pagina == "Assistente IA":
        data_chat(df)


if __name__ == "__main__":
    main()