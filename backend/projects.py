from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from banco.funcBancos import (
    buscar_projeto_por_id,
    buscar_projetos,
    buscar_usuario_por_codigo,
    inserir_projeto,
    atualizar_projeto,
    deletar_projeto,
)
from backend.auth import get_current_user

router = APIRouter(prefix="/api/projects", tags=["projects"], dependencies=[Depends(get_current_user)])


class ProjetoBase(BaseModel):
    empresa: str
    nome_projeto: str
    inicio_linha_base: date | None = None
    fim_linha_base: date | None = None
    inicio_previsto: date | None = None
    termino_previsto: date | None = None
    inicio_real: date | None = None
    termino_real: date | None = None
    predecessoras: str | None = None
    sucessoras: str | None = None
    responsavel_codigo: str
    percentual_conclusao: int = Field(0, ge=0, le=100)


class ProjetoCreate(ProjetoBase):
    pass


class ProjetoUpdate(BaseModel):
    empresa: str | None = None
    nome_projeto: str | None = None
    inicio_linha_base: date | None = None
    fim_linha_base: date | None = None
    inicio_previsto: date | None = None
    termino_previsto: date | None = None
    inicio_real: date | None = None
    termino_real: date | None = None
    predecessoras: str | None = None
    sucessoras: str | None = None
    responsavel_codigo: str | None = None
    percentual_conclusao: int | None = Field(None, ge=0, le=100)


class ProjetoOut(BaseModel):
    id: str
    empresa: str
    nome_projeto: str
    inicio_linha_base: date | None = None
    fim_linha_base: date | None = None
    inicio_previsto: date | None = None
    termino_previsto: date | None = None
    inicio_real: date | None = None
    termino_real: date | None = None
    predecessoras: str | None = None
    sucessoras: str | None = None
    responsavel_codigo: str
    responsavel_nome: str | None = None
    percentual_conclusao: int

    class Config:
        from_attributes = True


@router.get("/", response_model=list[ProjetoOut])
def listar_projetos(current_user: dict = Depends(get_current_user), empresa: str | None = Query(None, description="Filtra projetos pela empresa")):
    from banco.funcBancos import buscar_projetos_por_usuario
    projetos = buscar_projetos_por_usuario(current_user['codigo'])
    result = []
    for projeto in projetos:
        usuario = buscar_usuario_por_codigo(projeto["responsavel_codigo"])
        projeto_data = projeto.copy()
        projeto_data["responsavel_nome"] = usuario["nome"] if usuario else None
        result.append(projeto_data)
    return result


@router.get("/{projeto_id}", response_model=ProjetoOut)
def obter_projeto(projeto_id: str):
    projeto = buscar_projeto_por_id(projeto_id)
    if projeto is None:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")
    usuario = buscar_usuario_por_codigo(projeto["responsavel_codigo"])
    projeto["responsavel_nome"] = usuario["nome"] if usuario else None
    return projeto


@router.post("/", response_model=ProjetoOut, status_code=201)
def criar_projeto(projeto: ProjetoCreate):
    usuario = buscar_usuario_por_codigo(projeto.responsavel_codigo)
    if usuario is None:
        raise HTTPException(status_code=400, detail="Responsável não encontrado")
    if usuario["empresa"] != projeto.empresa:
        raise HTTPException(status_code=400, detail="Responsável deve pertencer à mesma empresa do projeto")

    projeto_id = inserir_projeto(
        projeto.empresa,
        projeto.nome_projeto,
        inicio_linha_base=projeto.inicio_linha_base,
        fim_linha_base=projeto.fim_linha_base,
        inicio_previsto=projeto.inicio_previsto,
        termino_previsto=projeto.termino_previsto,
        inicio_real=projeto.inicio_real,
        termino_real=projeto.termino_real,
        predecessoras=projeto.predecessoras,
        sucessoras=projeto.sucessoras,
        responsavel_codigo=projeto.responsavel_codigo,
        percentual_conclusao=projeto.percentual_conclusao,
    )
    created = buscar_projeto_por_id(projeto_id)
    created["responsavel_nome"] = usuario["nome"]
    return created


@router.put("/{projeto_id}", response_model=ProjetoOut)
def atualizar_projeto_por_id(projeto_id: str, dados: ProjetoUpdate):
    projeto_existente = buscar_projeto_por_id(projeto_id)
    if projeto_existente is None:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    if dados.responsavel_codigo is not None:
        usuario = buscar_usuario_por_codigo(dados.responsavel_codigo)
        if usuario is None:
            raise HTTPException(status_code=400, detail="Responsável não encontrado")
        empresa_atual = dados.empresa if dados.empresa is not None else projeto_existente["empresa"]
        if usuario["empresa"] != empresa_atual:
            raise HTTPException(status_code=400, detail="Responsável deve pertencer à mesma empresa do projeto")

    updated = atualizar_projeto(
        projeto_id,
        empresa=dados.empresa,
        nome_projeto=dados.nome_projeto,
        inicio_linha_base=dados.inicio_linha_base,
        fim_linha_base=dados.fim_linha_base,
        inicio_previsto=dados.inicio_previsto,
        termino_previsto=dados.termino_previsto,
        inicio_real=dados.inicio_real,
        termino_real=dados.termino_real,
        predecessoras=dados.predecessoras,
        sucessoras=dados.sucessoras,
        responsavel_codigo=dados.responsavel_codigo,
        percentual_conclusao=dados.percentual_conclusao,
    )
    usuario = buscar_usuario_por_codigo(updated["responsavel_codigo"])
    updated["responsavel_nome"] = usuario["nome"] if usuario else None
    return updated


@router.delete("/{projeto_id}", status_code=204)
def remover_projeto(projeto_id: str):
    projeto_existente = buscar_projeto_por_id(projeto_id)
    if projeto_existente is None:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")

    deletar_projeto(projeto_id)
