from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from banco.funcBancos import (
    buscar_projeto_por_id,
    inserir_risco, buscar_riscos, atualizar_risco, deletar_risco,
    inserir_pendencia, buscar_pendencias, atualizar_pendencia, deletar_pendencia,
    inserir_licao, buscar_licoes, atualizar_licao, deletar_licao,
    inserir_solicitacao_mudanca, buscar_solicitacoes_mudanca,
    atualizar_solicitacao_mudanca, deletar_solicitacao_mudanca,
)
from backend.auth import get_current_user

router = APIRouter(prefix="/api/notes", tags=["notes"], dependencies=[Depends(get_current_user)])


class NoteIn(BaseModel):
    projeto_id: str
    titulo: str
    descricao: str | None = None


class NoteUpdate(BaseModel):
    titulo: str | None = None
    descricao: str | None = None


# ----- RISCOS -----

@router.post('/riscos', status_code=201)
def criar_risco(payload: NoteIn):
    if not buscar_projeto_por_id(payload.projeto_id):
        raise HTTPException(status_code=400, detail='Projeto não encontrado')
    rid = inserir_risco(payload.projeto_id, payload.titulo, payload.descricao)
    return {"id": rid}

@router.get('/riscos')
def listar_riscos(projeto_id: str):
    return buscar_riscos(projeto_id)

@router.put('/riscos/{nota_id}')
def editar_risco(nota_id: int, payload: NoteUpdate):
    atualizar_risco(nota_id, payload.titulo, payload.descricao)
    return {"ok": True}

@router.delete('/riscos/{nota_id}', status_code=204)
def remover_risco(nota_id: int):
    deletar_risco(nota_id)


# ----- PENDÊNCIAS -----

@router.post('/pendencias', status_code=201)
def criar_pendencia(payload: NoteIn):
    if not buscar_projeto_por_id(payload.projeto_id):
        raise HTTPException(status_code=400, detail='Projeto não encontrado')
    pid = inserir_pendencia(payload.projeto_id, payload.titulo, payload.descricao)
    return {"id": pid}

@router.get('/pendencias')
def listar_pendencias(projeto_id: str):
    return buscar_pendencias(projeto_id)

@router.put('/pendencias/{nota_id}')
def editar_pendencia(nota_id: int, payload: NoteUpdate):
    atualizar_pendencia(nota_id, payload.titulo, payload.descricao)
    return {"ok": True}

@router.delete('/pendencias/{nota_id}', status_code=204)
def remover_pendencia(nota_id: int):
    deletar_pendencia(nota_id)


# ----- LIÇÕES APRENDIDAS -----

@router.post('/licoes', status_code=201)
def criar_licao(payload: NoteIn):
    if not buscar_projeto_por_id(payload.projeto_id):
        raise HTTPException(status_code=400, detail='Projeto não encontrado')
    lid = inserir_licao(payload.projeto_id, payload.titulo, payload.descricao)
    return {"id": lid}

@router.get('/licoes')
def listar_licoes(projeto_id: str):
    return buscar_licoes(projeto_id)

@router.put('/licoes/{nota_id}')
def editar_licao(nota_id: int, payload: NoteUpdate):
    atualizar_licao(nota_id, payload.titulo, payload.descricao)
    return {"ok": True}

@router.delete('/licoes/{nota_id}', status_code=204)
def remover_licao(nota_id: int):
    deletar_licao(nota_id)


# ----- SOLICITAÇÕES DE MUDANÇA -----

@router.post('/solicitacoes', status_code=201)
def criar_solicitacao(payload: NoteIn):
    if not buscar_projeto_por_id(payload.projeto_id):
        raise HTTPException(status_code=400, detail='Projeto não encontrado')
    sid = inserir_solicitacao_mudanca(payload.projeto_id, payload.titulo, payload.descricao)
    return {"id": sid}

@router.get('/solicitacoes')
def listar_solicitacoes(projeto_id: str):
    return buscar_solicitacoes_mudanca(projeto_id)

@router.put('/solicitacoes/{nota_id}')
def editar_solicitacao(nota_id: int, payload: NoteUpdate):
    atualizar_solicitacao_mudanca(nota_id, payload.titulo, payload.descricao)
    return {"ok": True}

@router.delete('/solicitacoes/{nota_id}', status_code=204)
def remover_solicitacao(nota_id: int):
    deletar_solicitacao_mudanca(nota_id)
