from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from banco.funcBancos import buscar_usuario_por_codigo, validar_credenciais

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginPayload(BaseModel):
    email: str
    senha: str


def get_current_user(request: Request):
    codigo = request.session.get('user_codigo')
    if not codigo:
        raise HTTPException(status_code=401, detail='Usuário não autenticado')
    user = buscar_usuario_por_codigo(codigo)
    if not user:
        raise HTTPException(status_code=401, detail='Usuário não autenticado')
    return user


@router.post("/login")
def login(payload: LoginPayload, request: Request):
    user = validar_credenciais(payload.email, payload.senha)
    if not user:
        raise HTTPException(status_code=401, detail="Credenciais inválidas")
    request.session['user_codigo'] = user.get('codigo')
    return {"ok": True}


@router.post('/logout')
def logout(request: Request):
    request.session.pop('user_codigo', None)
    return {"ok": True}


@router.get('/me')
def me(current_user: dict = Depends(get_current_user)):
    return {
        'codigo': current_user['codigo'],
        'nome': current_user['nome'],
        'empresa': current_user['empresa'],
    }
