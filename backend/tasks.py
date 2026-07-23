from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from banco.funcBancos import (
    buscar_projeto_por_id,
    buscar_tarefa_por_id,
    buscar_tarefas,
    inserir_tarefa,
    atualizar_tarefa,
    deletar_tarefa,
)
from backend.auth import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["tasks"], dependencies=[Depends(get_current_user)])


class TarefaBase(BaseModel):
    projeto_id: str
    nome_tarefa: str
    inicio_linha_base: str | None = None
    fim_linha_base: str | None = None
    inicio_previsto: str | None = None
    termino_previsto: str | None = None
    inicio_real: str | None = None
    termino_real: str | None = None
    percentual_conclusao: int = Field(0, ge=0, le=100)
    status: str = Field("A Fazer")
    responsavel_usuario_codigo: str | None = None


class TarefaCreate(TarefaBase):
    pass


class TarefaUpdate(BaseModel):
    nome_tarefa: str | None = None
    inicio_linha_base: str | None = None
    fim_linha_base: str | None = None
    inicio_previsto: str | None = None
    termino_previsto: str | None = None
    inicio_real: str | None = None
    termino_real: str | None = None
    percentual_conclusao: int | None = Field(None, ge=0, le=100)
    status: str | None = None
    responsavel_usuario_codigo: str | None = None


class TarefaOut(BaseModel):
    id: int
    projeto_id: str
    nome_tarefa: str
    inicio_linha_base: str | None = None
    fim_linha_base: str | None = None
    inicio_previsto: str | None = None
    termino_previsto: str | None = None
    inicio_real: str | None = None
    termino_real: str | None = None
    percentual_conclusao: int
    status: str
    responsavel_usuario_codigo: str | None = None

    class Config:
        from_attributes = True


@router.get("/", response_model=list[TarefaOut])
def listar_tarefas(projeto_id: str | None = Query(None, description="Filtra tarefas por projeto")):
    return buscar_tarefas(projeto_id=projeto_id)


@router.get("/{tarefa_id}", response_model=TarefaOut)
def obter_tarefa(tarefa_id: int):
    tarefa = buscar_tarefa_por_id(tarefa_id)
    if tarefa is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")
    return tarefa


@router.post("/", response_model=TarefaOut, status_code=201)
def criar_tarefa(tarefa: TarefaCreate):
    projeto = buscar_projeto_por_id(tarefa.projeto_id)
    if projeto is None:
        raise HTTPException(status_code=400, detail="Projeto não encontrado")

    tarefa_id = inserir_tarefa(
        tarefa.projeto_id,
        tarefa.nome_tarefa,
        inicio_linha_base=tarefa.inicio_linha_base,
        fim_linha_base=tarefa.fim_linha_base,
        inicio_previsto=tarefa.inicio_previsto,
        termino_previsto=tarefa.termino_previsto,
        inicio_real=tarefa.inicio_real,
        termino_real=tarefa.termino_real,
        percentual_conclusao=tarefa.percentual_conclusao,
        status=tarefa.status,
        responsavel_usuario_codigo=tarefa.responsavel_usuario_codigo,
    )
    created = buscar_tarefa_por_id(tarefa_id)
    if created is None:
        raise HTTPException(status_code=500, detail="Não foi possível criar a tarefa")
    return created


@router.put("/{tarefa_id}", response_model=TarefaOut)
def atualizar_tarefa_por_id(tarefa_id: int, dados: TarefaUpdate):
    tarefa_existente = buscar_tarefa_por_id(tarefa_id)
    if tarefa_existente is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")

    updated = atualizar_tarefa(
        tarefa_id,
        nome_tarefa=dados.nome_tarefa,
        inicio_linha_base=dados.inicio_linha_base,
        fim_linha_base=dados.fim_linha_base,
        inicio_previsto=dados.inicio_previsto,
        termino_previsto=dados.termino_previsto,
        inicio_real=dados.inicio_real,
        termino_real=dados.termino_real,
        percentual_conclusao=dados.percentual_conclusao,
        status=dados.status,
        responsavel_usuario_codigo=dados.responsavel_usuario_codigo,
    )
    if updated is None:
        raise HTTPException(status_code=500, detail="Não foi possível atualizar a tarefa")
    return updated


@router.delete("/{tarefa_id}", status_code=204)
def remover_tarefa(tarefa_id: int):
    tarefa_existente = buscar_tarefa_por_id(tarefa_id)
    if tarefa_existente is None:
        raise HTTPException(status_code=404, detail="Tarefa não encontrada")

    deletar_tarefa(tarefa_id)
