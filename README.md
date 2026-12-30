# 📊 Data Pilot | Intelligent Sales Analytics

**Transformando dados de vendas em informações estratégicas.**

O Data Pilot é uma aplicação desenvolvida em Python que une **Análise de Dados, Business Intelligence e Inteligência Artificial** para transformar dados comerciais em informações que apoiam a tomada de decisões.

A proposta é ir além da apresentação de números: organizar informações, identificar padrões, acompanhar resultados e permitir que os dados sejam explorados de maneira intuitiva, inclusive por meio de perguntas em linguagem natural.

Com dashboards interativos e um assistente integrado ao OpenRouter, a plataforma reúne diferentes perspectivas do desempenho comercial em um único ambiente.

## 🎯 Conhecendo a aplicação

O Data Pilot foi estruturado em três áreas de análise, complementadas por um assistente inteligente.

### 📊 1. Dashboard executivo

Uma visão consolidada dos principais indicadores do negócio, permitindo acompanhar o desempenho geral das vendas.

- Receita total.
- Total de pedidos.
- Ticket médio.
- Clientes únicos.
- Taxa de cancelamento.
- Evolução mensal do faturamento.
- Indicadores gerais de desempenho.

### 📈 2. Análise de vendas

Uma visão mais detalhada do comportamento comercial, explorando a distribuição e a evolução das vendas.

- Faturamento por categoria.
- Distribuição geográfica das vendas.
- Faturamento por cidade.
- Evolução das vendas ao longo do tempo.
- Identificação de altas e quedas no desempenho comercial.

### 📦 3. Desempenho dos produtos

Análise individual e comparativa dos produtos para identificar aqueles que mais contribuem para os resultados.

- Ranking dos produtos mais vendidos.
- Comparação entre quantidade vendida e faturamento.
- Participação dos produtos na receita.
- Evolução das vendas por produto.
- Indicadores de desempenho e comparação entre produtos.

### 🤖 4. Assistente inteligente

Uma camada de interação que permite consultar informações comerciais sem precisar navegar manualmente por todos os indicadores.

- Consultas em linguagem natural, em português.
- Identificação das ferramentas conforme a intenção da pergunta.
- Execução de funções Python para obter métricas calculadas.
- Respostas contextualizadas com base nos dados disponíveis.

## 🖥️ Demonstração da aplicação

Confira algumas telas e funcionalidades do Data Pilot:

### 📊 Dashboard executivo

![Visão geral](images/visao_geral.png)

### 📈 Análise de vendas

![Análise de vendas](images/analises_vendas.png)

### 📦 Análise de produtos

![Análise de produtos](images/analises_produtos.png)

### 🤖 Assistente inteligente

![Assistente inteligente](images/assistente_ia.png)

## ⚙️ Como funciona

O projeto combina o processamento de dados em Python com recursos de visualização e interpretação de linguagem natural.

O fluxo de funcionamento pode ser resumido em quatro etapas:

1. **Preparação dos dados:** utilização do Pandas para manipular, organizar e preparar as informações comerciais.
2. **Cálculo dos indicadores:** funções Python realizam os cálculos das métricas e dos resultados utilizados nas análises.
3. **Visualização:** Streamlit e Plotly apresentam os dados em dashboards e gráficos interativos.
4. **Interação inteligente:** o OpenRouter conecta a aplicação a modelos de linguagem, permitindo interpretar perguntas e elaborar respostas com base nas informações disponibilizadas.

**Princípio do projeto: o Python calcula, o modelo interpreta e explica.**

Dessa forma, os cálculos ficam sob responsabilidade das funções de análise, enquanto o modelo de linguagem atua na interpretação das solicitações e na comunicação dos resultados.

## 🧰 Tecnologias utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal e lógica de processamento |
| Pandas | Tratamento e manipulação de dados |
| Streamlit | Desenvolvimento da interface |
| Plotly | Gráficos e visualizações interativas |
| OpenRouter | Integração com modelos de linguagem |
| UV | Gerenciamento de dependências e ambiente |
| Git e GitHub | Versionamento e documentação |

## 🗂️ Estrutura do projeto

```text
DATA-PILOT/
│
├── data/
│   └── Dados originais de vendas
│
├── data_processed/
│   └── Dados tratados
│
├── docs/
│   └── images/
│       ├── visao_geral.png
│       ├── analises_vendas.png
│       ├── analises_produtos.png
│       └── assistente_ia.png
│
├── src/
│   └── Módulos de processamento,
│       métricas e integração com IA
│
├── .env.example
├── .gitignore
├── estilo.css
├── main.py
├── pyproject.toml
└── uv.lock
```

O ambiente virtual `.venv` e o arquivo `.env` são mantidos localmente e não devem ser publicados no repositório.

## 🚀 Como executar o projeto

### 1. Pré-requisitos

Antes de começar, é necessário ter:

- Python instalado.
- Git instalado.
- UV instalado.
- Conta e chave de API do [OpenRouter](https://openrouter.ai/).

### 2. Clonar o repositório

```bash
git clone URL_DO_REPOSITORIO
cd DATA-PILOT
```

### 3. Instalar as dependências

```bash
uv sync
```

### 4. Configurar as variáveis de ambiente

Crie uma cópia do arquivo `.env.example` com o nome `.env`.

Configure suas credenciais:

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

Substitua `sua_chave_aqui` pela sua chave pessoal do OpenRouter.

🔒 **Importante:** nunca compartilhe ou publique o arquivo `.env`, pois ele contém credenciais de acesso.

### 5. Executar a aplicação

```bash
uv run streamlit run main.py
```

A aplicação será disponibilizada localmente pelo Streamlit.

## 🔐 Segurança

As credenciais de acesso são armazenadas em variáveis de ambiente.

O arquivo `.env` está incluído no `.gitignore`, enquanto o `.env.example` disponibiliza um modelo de configuração sem informações confidenciais.

## 🚀 Objetivo e aprendizado

O Data Pilot nasceu como um projeto prático de Engenharia de Software e Análise de Dados, com o objetivo de explorar como diferentes tecnologias podem trabalhar juntas para transformar dados em informações úteis.

Durante seu desenvolvimento, foram trabalhadas competências relacionadas a:

- Preparação e transformação de dados.
- Desenvolvimento de indicadores e métricas.
- Construção de dashboards interativos.
- Análise e visualização de informações comerciais.
- Integração com modelos de linguagem.
- Implementação de consultas em linguagem natural.
- Organização, versionamento e documentação de aplicações Python.

Além da proposta inicial de um painel de vendas com assistente inteligente, novas funcionalidades foram incorporadas para ampliar as possibilidades de exploração e interpretação dos dados.

## 👩‍💻 Autoria

**Desenvolvido por Mayara Borges**

Projeto de portfólio | Engenharia de Software

*Tecnologia, dados e inteligência trabalhando juntos para transformar informações em decisões.*