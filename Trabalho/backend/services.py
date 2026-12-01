from typing import Any
from backend.repositories import TarefaRepository

STATUS_VALIDOS = {"pendente", "em_andamento", "concluida"}


class TarefaService:
    """Camada de regras de negócio invocada pelo Controller/API."""

    def __init__(self, repository: TarefaRepository | None = None) -> None:
        self.repository = repository or TarefaRepository()

    def listar_tarefas(self) -> list[dict[str, Any]]:
        return self.repository.listar()

    def criar_tarefa(self, titulo: str, descricao: str = "") -> dict[str, Any]:
        titulo_limpo = titulo.strip()
        if not titulo_limpo:
            raise ValueError("O título da tarefa é obrigatório.")

        payload = {
            "titulo": titulo_limpo,
            "descricao": descricao.strip(),
            "status": "pendente",
        }
        return self.repository.criar(payload)

    def alterar_status(self, tarefa_id: str, novo_status: str) -> dict[str, Any]:
        if novo_status not in STATUS_VALIDOS:
            raise ValueError(f"Status inválido. Use um de: {', '.join(STATUS_VALIDOS)}")
        return self.repository.atualizar_status(tarefa_id, novo_status)

    def remover_tarefa(self, tarefa_id: str) -> bool:
        return self.repository.excluir(tarefa_id)