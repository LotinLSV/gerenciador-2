import os
import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile, File
from fastapi.responses import FileResponse

from banco.funcBancos import (
    buscar_arquivo_por_id,
    buscar_arquivos,
    buscar_projeto_por_id,
    deletar_arquivo_db,
    inserir_arquivo,
)
from backend.auth import get_current_user

router = APIRouter(prefix="/api/attachments", tags=["attachments"], dependencies=[Depends(get_current_user)])

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB


@router.post("/", status_code=201)
async def upload_arquivo(
    projeto_id: str = Form(...),
    file: UploadFile = File(...),
):
    if not buscar_projeto_por_id(projeto_id):
        raise HTTPException(status_code=400, detail="Projeto não encontrado")

    project_dir = UPLOAD_DIR / projeto_id
    project_dir.mkdir(exist_ok=True)

    ext = Path(file.filename).suffix if file.filename else ""
    nome_arquivo = f"{uuid.uuid4().hex}{ext}"
    file_path = project_dir / nome_arquivo

    with open(file_path, "wb") as f:
        content = await file.read()
        if len(content) > MAX_SIZE_BYTES:
            file_path.unlink(missing_ok=True)
            raise HTTPException(status_code=413, detail="Arquivo excede o limite de 20 MB")
        f.write(content)

    tamanho = len(content)
    arquivo_id = inserir_arquivo(projeto_id, file.filename or nome_arquivo, nome_arquivo, tamanho)
    return {"id": arquivo_id, "nome_original": file.filename}


@router.get("/")
def listar_arquivos(projeto_id: str):
    return buscar_arquivos(projeto_id)


@router.get("/{arquivo_id}/download")
def download_arquivo(arquivo_id: int):
    arquivo = buscar_arquivo_por_id(arquivo_id)
    if not arquivo:
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")

    file_path = UPLOAD_DIR / arquivo["projeto_id"] / arquivo["nome_arquivo"]
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Arquivo não encontrado no servidor")

    return FileResponse(
        path=str(file_path),
        filename=arquivo["nome_original"],
        media_type="application/octet-stream",
    )


@router.delete("/{arquivo_id}", status_code=204)
def remover_arquivo(arquivo_id: int):
    arquivo = buscar_arquivo_por_id(arquivo_id)
    if not arquivo:
        raise HTTPException(status_code=404, detail="Arquivo não encontrado")

    file_path = UPLOAD_DIR / arquivo["projeto_id"] / arquivo["nome_arquivo"]
    if file_path.exists():
        file_path.unlink()

    deletar_arquivo_db(arquivo_id)
