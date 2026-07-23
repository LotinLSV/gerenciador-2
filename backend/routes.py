from pathlib import Path
from fastapi import APIRouter, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from banco.funcBancos import buscar_usuario_por_codigo

router = APIRouter()
frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

router.mount("/static", StaticFiles(directory=frontend_dir), name="static")

# rotas de navegação
@router.get("/")
def home():
    return FileResponse(frontend_dir / "index.html")


@router.get("/about")
def about():
    return FileResponse(frontend_dir / "about.html")

@router.get("/login")
def login():
    return FileResponse(frontend_dir / "login.html")

@router.get("/register")
def register():
    return FileResponse(frontend_dir / "cadUser.html")


@router.get("/projects")
def projects(request: Request):
    codigo = request.session.get('user_codigo')
    if not codigo or not buscar_usuario_por_codigo(codigo):
        return FileResponse(frontend_dir / "login.html")
    return FileResponse(frontend_dir / "projects.html")


@router.get("/project/{project_id}")
def project(project_id: str, request: Request):
    codigo = request.session.get('user_codigo')
    if not codigo or not buscar_usuario_por_codigo(codigo):
        return FileResponse(frontend_dir / "login.html")
    return FileResponse(frontend_dir / "project.html")


@router.get("/reports")
def reports(request: Request):
    codigo = request.session.get('user_codigo')
    if not codigo or not buscar_usuario_por_codigo(codigo):
        return FileResponse(frontend_dir / "login.html")
    return FileResponse(frontend_dir / "reports.html")