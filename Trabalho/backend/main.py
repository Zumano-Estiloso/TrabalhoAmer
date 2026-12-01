from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.services import TarefaService
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(
    title="Serviço de Tarefas - Arquitetura em Camadas",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

service = TarefaService()


class TarefaCreate(BaseModel):
    titulo: str
    descricao: str = ""


class StatusUpdate(BaseModel):
    status: str


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "servico": "tarefas-api"}


@app.get("/tarefas")
def get_tarefas() -> list[dict]:
    try:
        return service.listar_tarefas()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/tarefas", status_code=201)
def post_tarefa(payload: TarefaCreate) -> dict:
    try:
        return service.criar_tarefa(payload.titulo, payload.descricao)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.patch("/tarefas/{tarefa_id}/status")
def patch_status(tarefa_id: str, payload: StatusUpdate) -> dict:
    try:
        return service.alterar_status(tarefa_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.delete("/tarefas/{tarefa_id}")
def delete_tarefa(tarefa_id: str) -> dict[str, bool]:
    try:
        ok = service.remover_tarefa(tarefa_id)
        return {"removido": ok}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc