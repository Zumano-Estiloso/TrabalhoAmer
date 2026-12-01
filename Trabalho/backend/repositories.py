import os
from typing import Any, cast
from supabase import Client, create_client


class TarefaRepository:
    """Camada responsável exclusivamente pela comunicação com o Supabase."""

    def __init__(self) -> None:
        url = os.getenv("SUPABASE_URL", "").strip()
        key = os.getenv("SUPABASE_KEY", "").strip()
        if not url or not key:
            raise ValueError("Configure SUPABASE_URL e SUPABASE_KEY no ambiente.")
        self.client: Client = create_client(url, key)
        self.table = "tarefas"

    def listar(self) -> list[dict[str, Any]]:
        response = (
            self.client.table(self.table)
            .select("*")
            .order("criado_em", desc=True)
            .execute()
        )
        return cast(list[dict[str, Any]], response.data or [])

    def criar(self, dados: dict[str, Any]) -> dict[str, Any]:
        response = self.client.table(self.table).insert(dados).execute()
        itens = cast(list[dict[str, Any]], response.data or [])
        return itens[0] if itens else {}

    def atualizar_status(self, tarefa_id: str, status: str) -> dict[str, Any]:
        response = (
            self.client.table(self.table)
            .update({"status": status})
            .eq("id", tarefa_id)
            .execute()
        )
        itens = cast(list[dict[str, Any]], response.data or [])
        return itens[0] if itens else {}

    def excluir(self, tarefa_id: str) -> bool:
        self.client.table(self.table).delete().eq("id", tarefa_id).execute()
        return True