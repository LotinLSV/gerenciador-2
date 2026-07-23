from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, EmailStr

from banco.funcBancos import (
    atualizar_usuario,
    buscar_usuario_por_email,
    buscar_usuario_por_id,
    buscar_usuarios,
    buscar_usuarios_por_empresa,
    inserir_usuario,
    deletar_usuario,
)
from backend.auth import get_current_user

router = APIRouter(prefix="/api/users", tags=["users"])


class UsuarioCreate(BaseModel):
    empresa: str
    nome: str
    email: EmailStr
    senha: str


class UsuarioUpdate(BaseModel):
    empresa: str | None = None
    nome: str | None = None
    email: EmailStr | None = None
    senha: str | None = None


class UsuarioOut(BaseModel):
    id: int
    empresa: str
    nome: str
    email: EmailStr
    codigo: str

    class Config:
        from_attributes = True


@router.get("/", response_model=List[UsuarioOut])
def listar_usuarios(empresa: str | None = Query(None, description="Filtra usuários pela empresa"), current_user: dict = Depends(get_current_user)):
    return buscar_usuarios(empresa=empresa)


@router.get("/{usuario_id}", response_model=UsuarioOut)
def obter_usuario(usuario_id: int, current_user: dict = Depends(get_current_user)):
    usuario = buscar_usuario_por_id(usuario_id)
    if usuario is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return usuario


@router.post("/", response_model=UsuarioOut, status_code=201)
def criar_usuario(usuario: UsuarioCreate):
    existing = buscar_usuario_por_email(usuario.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email já cadastrado")

    inserir_usuario(usuario.empresa, usuario.nome, usuario.email, usuario.senha)
    created = buscar_usuario_por_email(usuario.email)
    if created is None:
        raise HTTPException(status_code=500, detail="Não foi possível criar o usuário")
    return created


@router.put("/{usuario_id}", response_model=UsuarioOut)
def atualizar_usuario_por_id(usuario_id: int, dados: UsuarioUpdate, current_user: dict = Depends(get_current_user)):
    usuario_existente = buscar_usuario_por_id(usuario_id)
    if usuario_existente is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    if dados.email is not None:
        outro_usuario = buscar_usuario_por_email(dados.email)
        if outro_usuario and outro_usuario["id"] != usuario_id:
            raise HTTPException(status_code=400, detail="Email já cadastrado")

    updated = atualizar_usuario(
        usuario_id,
        empresa=dados.empresa,
        nome=dados.nome,
        email=dados.email,
        senha=dados.senha,
    )
    if updated is None:
        raise HTTPException(status_code=500, detail="Não foi possível atualizar o usuário")
    return updated


@router.get("/empresa/usuarios", response_model=List[UsuarioOut])
def listar_usuarios_empresa(current_user: dict = Depends(get_current_user)):
    """Lista todos os usuários da mesma empresa do usuário logado"""
    return buscar_usuarios_por_empresa(current_user['empresa'])


@router.delete("/{usuario_id}", status_code=204)
def remover_usuario(usuario_id: int, current_user: dict = Depends(get_current_user)):
    usuario_existente = buscar_usuario_por_id(usuario_id)
    if usuario_existente is None:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    deletar_usuario(usuario_id)
