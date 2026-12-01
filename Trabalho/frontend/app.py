import os
from typing import Any
import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(
    page_title="Gerenciador de Tarefas",
    page_icon="📋",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 3.8rem;
            padding-bottom: 2.5rem;
            max-width: 1120px;
        }
        .app-header {
            background: linear-gradient(125deg, #1d4ed8 0%, #7c3aed 52%, #0891b2 100%);
            border: 1px solid rgba(255, 255, 255, 0.16);
            padding: 1.45rem 1.7rem;
            border-radius: 16px;
            margin-bottom: 1rem;
            box-shadow: 0 12px 28px rgba(29, 78, 216, 0.25);
        }
        .app-title {
            font-size: 1.7rem;
            font-weight: 800;
            color: #ffffff;
            letter-spacing: -0.02em;
            margin: 0 0 0.28rem 0;
        }
        .app-subtitle {
            font-size: 0.94rem;
            color: rgba(248, 250, 252, 0.88);
            margin: 0;
        }
        .status-badge {
            display: inline-block;
            padding: 0.18rem 0.65rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            margin-left: 0.45rem;
        }
        .status-pendente {
            background: linear-gradient(90deg, rgba(245, 158, 11, 0.22), rgba(249, 115, 22, 0.22));
            color: #fbbf24;
            border: 1px solid rgba(251, 191, 36, 0.42);
        }
        .status-andamento {
            background: linear-gradient(90deg, rgba(59, 130, 246, 0.22), rgba(6, 182, 212, 0.22));
            color: #38bdf8;
            border: 1px solid rgba(56, 189, 248, 0.42);
        }
        .status-concluida {
            background: linear-gradient(90deg, rgba(16, 185, 129, 0.22), rgba(52, 211, 153, 0.22));
            color: #34d399;
            border: 1px solid rgba(52, 211, 153, 0.42);
        }
        div[data-testid="stMetric"] {
            background: linear-gradient(145deg, rgba(30, 41, 59, 0.85), rgba(15, 23, 42, 0.92));
            border: 1px solid rgba(129, 140, 248, 0.28);
            border-radius: 14px;
            padding: 0.85rem 1.05rem;
            box-shadow: 0 6px 18px rgba(2, 6, 23, 0.25);
        }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: linear-gradient(145deg, rgba(30, 41, 59, 0.55), rgba(15, 23, 42, 0.75));
            border-color: rgba(148, 163, 184, 0.24) !important;
            border-radius: 14px !important;
        }
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button[kind="primary"] {
            background: linear-gradient(90deg, #2563eb 0%, #7c3aed 100%);
            border: none;
            color: #ffffff;
            font-weight: 600;
        }
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button[kind="primary"]:hover {
            background: linear-gradient(90deg, #1d4ed8 0%, #6d28d9 100%);
            color: #ffffff;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

STATUS_OPCOES = ["pendente", "em_andamento", "concluida"]


def buscar_tarefas() -> list[dict[str, Any]]:
    resp = requests.get(f"{BACKEND_URL}/tarefas", timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return data if isinstance(data, list) else []


def criar_tarefa(payload: dict[str, Any]) -> dict[str, Any]:
    resp = requests.post(f"{BACKEND_URL}/tarefas", json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()


def atualizar_status(tarefa_id: Any, novo_status: str) -> dict[str, Any]:
    resp = requests.patch(
        f"{BACKEND_URL}/tarefas/{tarefa_id}/status",
        json={"status": novo_status},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def excluir_tarefa(tarefa_id: Any) -> None:
    resp = requests.delete(f"{BACKEND_URL}/tarefas/{tarefa_id}", timeout=10)
    resp.raise_for_status()


def render_badge(status: str) -> str:
    valor = str(status).strip().lower().replace(" ", "_")
    if valor in {"concluída", "concluida", "done"}:
        return '<span class="status-badge status-concluida">Concluída</span>'
    if valor in {"em_andamento", "em andamento", "progresso", "doing"}:
        return '<span class="status-badge status-andamento">Em andamento</span>'
    return '<span class="status-badge status-pendente">Pendente</span>'


def render_navbar() -> str:
    st.markdown(
        """
        <div class="app-header">
            <div class="app-title">📋 Gerenciador de Tarefas</div>
            <div class="app-subtitle">Frontend Streamlit • Backend FastAPI • Banco Supabase</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    opcoes = ["📋 Tarefas", "➕ Nova Tarefa", "🛜 Conexão"]
    if hasattr(st, "segmented_control"):
        selecionada = st.segmented_control(
            "Navegação",
            options=opcoes,
            default=opcoes[0],
            label_visibility="collapsed",
        )
        return selecionada or opcoes[0]
    return st.radio("Navegação", opcoes, horizontal=True, label_visibility="collapsed")


def render_aba_tarefas(tarefas: list[dict[str, Any]]) -> None:
    total = len(tarefas)
    concluidas = sum(
        1 for t in tarefas if str(t.get("status", "")).lower() in {"concluida", "concluída", "done"}
    )
    pendentes = total - concluidas

    c1, c2, c3 = st.columns(3)
    c1.metric("Total de Tarefas", total)
    c2.metric("Pendentes", pendentes)
    c3.metric("Concluídas", concluidas)

    st.divider()

    col_filtro, col_busca = st.columns([1, 2])
    with col_filtro:
        filtro_status = st.selectbox(
            "Status",
            ["Todos", "pendente", "em_andamento", "concluida"],
        )
    with col_busca:
        busca = st.text_input("Buscar", placeholder="Filtrar por título ou descrição...")

    filtradas = tarefas
    if filtro_status != "Todos":
        filtradas = [
            t for t in filtradas
            if str(t.get("status", "")).strip().lower().replace(" ", "_") == filtro_status
        ]
    if busca.strip():
        termo = busca.strip().lower()
        filtradas = [
            t for t in filtradas
            if termo in str(t.get("titulo", "")).lower()
            or termo in str(t.get("descricao", "")).lower()
        ]

    if not filtradas:
        st.info("Nenhuma tarefa encontrada para os filtros selecionados.")
        return

    for tarefa in filtradas:
        tarefa_id = tarefa.get("id")
        titulo = tarefa.get("titulo", "Sem título")
        descricao = tarefa.get("descricao", "")
        status_atual = str(tarefa.get("status", "pendente")).strip().lower().replace(" ", "_")
        idx_atual = STATUS_OPCOES.index(status_atual) if status_atual in STATUS_OPCOES else 0

        with st.container(border=True):
            col_info, col_acoes = st.columns([4, 2])
            with col_info:
                st.markdown(f"**{titulo}** {render_badge(status_atual)}", unsafe_allow_html=True)
                if descricao:
                    st.caption(descricao)
            with col_acoes:
                novo_status = st.selectbox(
                    "Alterar status",
                    options=STATUS_OPCOES,
                    index=idx_atual,
                    key=f"status_sel_{tarefa_id}",
                    label_visibility="collapsed",
                )
                b_alterar, b_del = st.columns(2)
                if b_alterar.button(
                    "Alterar status",
                    key=f"btn_status_{tarefa_id}",
                    type="primary",
                    use_container_width=True,
                ):
                    try:
                        atualizar_status(tarefa_id, novo_status)
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Erro ao atualizar status: {exc}")
                if b_del.button(
                    "Excluir",
                    key=f"del_{tarefa_id}",
                    type="secondary",
                    use_container_width=True,
                ):
                    try:
                        excluir_tarefa(tarefa_id)
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Erro ao excluir tarefa: {exc}")


def render_aba_nova_tarefa() -> None:
    st.subheader("Nova Tarefa")
    with st.form("form_nova_tarefa", clear_on_submit=True):
        titulo = st.text_input("Título*", placeholder="Ex.: Finalizar arquitetura do sistema")
        descricao = st.text_area("Descrição", placeholder="Detalhes adicionais da tarefa...")
        submitted = st.form_submit_button("Criar Tarefa", type="primary")

    if submitted:
        if not titulo.strip():
            st.warning("Informe um título antes de salvar.")
            return
        payload = {
            "titulo": titulo.strip(),
            "descricao": descricao.strip(),
        }
        try:
            criar_tarefa(payload)
            st.success("Tarefa criada com sucesso.")
        except Exception as exc:
            st.error(f"Falha ao criar tarefa: {exc}")


def render_aba_conexao() -> None:
    st.subheader("Status da Conexão")
    st.code(f"BACKEND_URL={BACKEND_URL}", language="bash")
    if st.button("Testar conexão com o backend"):
        try:
            tarefas = buscar_tarefas()
            st.success(f"Conexão ativa. {len(tarefas)} tarefa(s) retornada(s) pela API.")
        except Exception as exc:
            st.error(f"Falha na conexão: {exc}")


def main() -> None:
    aba = render_navbar()

    try:
        tarefas = buscar_tarefas()
    except Exception as exc:
        st.error(f"Não foi possível carregar as tarefas do backend ({BACKEND_URL}): {exc}")
        tarefas = []

    if aba == "📋 Tarefas":
        render_aba_tarefas(tarefas)
    elif aba == "➕ Nova Tarefa":
        render_aba_nova_tarefa()
    elif aba == "🛜 Conexão":
        render_aba_conexao()


if __name__ == "__main__":
    main()