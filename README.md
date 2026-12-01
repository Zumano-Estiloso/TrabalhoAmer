# 📋 Gerenciador de Tarefas — Arquitetura em Camadas e Front-Back Separados

Aplicação web de gerenciamento de tarefas (**CRUD** completo) desenvolvida para a disciplina de **Projeto e Arquitetura de Sistemas** (Universidade de Fortaleza — UNIFOR), aplicando os padrões arquiteturais de **Camadas (Layers) / MVC** e **Front-Back Separados**.

---

## 🏗️ Visão Geral da Arquitetura

O sistema é dividido em dois serviços desacoplados que se comunicam exclusivamente via protocolo HTTP/REST, utilizando o **Supabase** (PostgreSQL) como provedor de banco de dados na nuvem:

```text
┌───────────────────────────┐       HTTP / REST (JSON)       ┌──────────────────────────────────────────┐
│         Frontend          │ ─────────────────────────────▶ │                 Backend                  │
│   Streamlit (app.py)      │ ◀───────────────────────────── │         FastAPI (main.py)                │
│   Porta: 8501             │                                │         Porta: 8000                      │
└───────────────────────────┘                                └────────────────────┬─────────────────────┘
                                                                                  │
                                                             ┌────────────────────▼─────────────────────┐
                                                             │          Camada de Serviço               │
                                                             │       (backend/services.py)              │
                                                             └────────────────────┬─────────────────────┘
                                                                                  │
                                                             ┌────────────────────▼─────────────────────┐
                                                             │        Camada de Repositório             │
                                                             │      (backend/repositories.py)           │
                                                             └────────────────────┬─────────────────────┘
                                                                                  │
                                                                                  ▼
                                                                   [ Supabase (PostgreSQL) ]
```

### Mapeamento com os Requisitos do Trabalho
* **Item 2.1 — Implementação (Camadas / MVC):**
  * **Apresentação (`frontend/app.py` e `backend/main.py`):** Interface interativa no Streamlit com navegação por abas (*Navbar*) e rotas REST expostas pelo FastAPI com validação via Pydantic.
  * **Negócio (`backend/services.py`):** Centraliza as regras de validação e orquestra as operações do CRUD (`TarefaService`).
  * **Acesso a Dados (`backend/repositories.py`):** Isola toda a persistência e consultas à tabela `tarefas` no Supabase (`TarefaRepository`), protegendo credenciais por meio de variáveis de ambiente.
  * **Decisão Arquitetural sobre Microsserviços:** Optou-se por um serviço de backend coeso organizado em camadas em vez de fragmentar um domínio CRUD simples em múltiplos microsserviços distribuídos, evitando sobrecarga de rede, latência e complexidade desnecessária de sincronização.
* **Item 2.2 — Implementação de Serviço (Front-Back Separados):**
  * O frontend (**Streamlit**) não possui acesso direto ao banco de dados nem armazena chaves do Supabase. Todas as operações são requisitadas via HTTP à API **FastAPI** configurada em `BACKEND_URL`.

---

## 📁 Estrutura de Diretórios

```text
Trabalho/
├── backend/
│   ├── main.py            # Rotas FastAPI, schemas Pydantic e tratamento de exceções HTTP
│   ├── services.py        # Camada de serviço e regras de negócio
│   └── repositories.py    # Camada de repositório e integração com o Supabase
├── frontend/
│   └── app.py             # Interface Streamlit com navbar, métricas, filtros e ações CRUD
├── .env                   # Variáveis de ambiente locais (não versionar)
├── requirements.txt       # Dependências do projeto
└── README.md              # Documentação técnica e guia de execução
```

---

## 🔌 Endpoints da API (Backend)

| Método | Rota | Descrição | Payload (JSON) |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Verifica a disponibilidade do serviço | — |
| `GET` | `/tarefas` | Lista todas as tarefas cadastradas | — |
| `POST` | `/tarefas` | Cria uma nova tarefa | `{"titulo": "...", "descricao": "..."}` |
| `PATCH` | `/tarefas/{tarefa_id}/status` | Atualiza o status de uma tarefa | `{"status": "pendente" \| "em_andamento" \| "concluida"}` |
| `DELETE` | `/tarefas/{tarefa_id}` | Remove uma tarefa pelo ID | — |

---

## ⚙️ Pré-requisitos e Instalação

1. **Python 3.10+** instalado.
2. Crie e ative o ambiente virtual na raiz do projeto:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Instale as dependências:
   ```powershell
   pip install -r requirements.txt
   ```
4. Certifique-se de que a tabela `tarefas` esteja criada no **Supabase** com as colunas `id`, `titulo`, `descricao` e `status`.

---

## 🚀 Como Executar a Aplicação

Para rodar o sistema completo localmente, abra **dois terminais** na raiz do projeto (ambos com o ambiente `(.venv)` ativado):

### 1️⃣ Terminal 1 — Iniciar o Backend (FastAPI)
```powershell
$env:SUPABASE_URL="https://frdtnofbcdwwxtutfhm.supabase.co"
$env:SUPABASE_KEY="sb_publishable_nmKs1ABd21zePQr8HTRI8Q_9nf_B9py"
uvicorn backend.main:app --reload --port 8000
```
* A API ficará disponível em: `http://127.0.0.1:8000`
* Documentação interativa (Swagger UI): `http://127.0.0.1:8000/docs`

### 2️⃣ Terminal 2 — Iniciar o Frontend (Streamlit)
```powershell
$env:BACKEND_URL="http://127.0.0.1:8000"
streamlit run frontend/app.py
```
* A interface web abrirá automaticamente no navegador em: `http://localhost:8501`

---

## 🖥️ Funcionalidades do Frontend

* **📋 Tarefas:** Exibe métricas resumidas (*Total*, *Pendentes*, *Concluídas*), filtro por status, busca textual, alteração de status (`pendente`, `em_andamento`, `concluida`) e exclusão de tarefas.
* **➕ Nova Tarefa:** Formulário dedicado para cadastro de novas tarefas com título e descrição.
* **🛜 Conexão:** Exibe a URL configurada do backend (`BACKEND_URL`) e permite testar a comunicação ativa com a API.
