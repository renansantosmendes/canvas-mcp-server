# canvas-mcp-server

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![MCP](https://img.shields.io/badge/MCP-2.0.0-000000) ![FastAPI](https://img.shields.io/badge/FastAPI-0.141.1-009688?logo=fastapi&logoColor=white) ![httpx](https://img.shields.io/badge/httpx-0.29.0-2CA5E0) ![pytest](https://img.shields.io/badge/pytest-9.0.3-0A9EDC?logo=pytest&logoColor=white) ![Vercel](https://img.shields.io/badge/Vercel-deploy-000000?logo=vercel&logoColor=white)

<p align="center">
  <img src="assets/canvas-mcp-logo.png" alt="Canvas and MCP logos, unofficial project" width="520">
</p>

Servidor MCP que expõe a API do Canvas como tools, para um agente ler e, quando
autorizado, alterar cursos, módulos e outros conteúdos.

## Arquitetura

```mermaid
flowchart LR
    agent["Cliente MCP<br/>(agente)"] -->|"POST /mcp"| vercel["Vercel<br/>api/index.py"]
    vercel --> app["FastAPI + FastMCP<br/>canvas_mcp.server"]
    app --> tools["tools/<br/>courses, modules"]
    tools --> client["canvas/client.py<br/>Bearer, paginação, erros"]
    client -->|"HTTPS"| canvas["Canvas REST API"]
```

- `api/index.py` é a entrada do Vercel. Só acrescenta `src/` ao caminho e importa o app.
- `src/canvas_mcp/server.py` registra as tools no FastMCP e monta o app em streamable HTTP.
- `src/canvas_mcp/tools/` agrupa as tools por área do Canvas. Cada função usa o cliente e
  devolve um dicionário resumido, ou `{"error": ...}` quando a chamada falha.
- `src/canvas_mcp/canvas/client.py` é o único lugar que conhece a API do Canvas: autenticação,
  paginação pelo cabeçalho `Link`, tempo limite e erros.

## Tools

| Tool | Tipo | O que faz |
| --- | --- | --- |
| `list_courses` | leitura | Lista os cursos publicados com matrícula ativa para o token. |
| `get_course` | leitura | Mostra nome, código, período, datas e número de alunos de um curso. |
| `list_modules` | leitura | Lista os módulos de um curso, na ordem em que aparecem para os alunos. |
| `create_module` | **escrita** | Cria um módulo. Por padrão fica como rascunho; `published=True` mostra para os alunos na hora. |

## Variáveis de ambiente

| Variável | Obrigatória | Descrição |
| --- | --- | --- |
| `CANVAS_API_KEY` | sim | Token de acesso à API do Canvas. Nunca é impresso nem devolvido pelas tools. |
| `CANVAS_BASE_URL` | não | URL do Canvas. Padrão: `https://pucminas.instructure.com`. |

Copie `.env.example` para `.env` em desenvolvimento. No Vercel, configure as variáveis no
painel do projeto.

## Rodando localmente

```bash
uv venv .venv
uv pip install -r requirements.txt -r requirements-dev.txt
PYTHONPATH=src python -m uvicorn canvas_mcp.server:app --port 8000
```

## Testes

```bash
python -m pytest
```

Os testes usam `httpx.MockTransport`, então não chamam o Canvas. Para cada tool há testes
do caminho, do método e dos parâmetros enviados, e dos erros.

## Deploy no Vercel

`vercel.json` usa `api/index.py` como função, inclui `src/**` no pacote e reescreve todas as
rotas para ela. O servidor usa `stateless_http=True`, então não guarda sessão entre chamadas.
