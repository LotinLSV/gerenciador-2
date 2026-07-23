from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
from backend.routes import router as frontend_router
from backend.projects import router as project_router
from backend.tasks import router as task_router
from backend.users import router as user_router
from backend.auth import router as auth_router
from backend.notes import router as notes_router
from backend.attachments import router as attachments_router
from backend.reports import router as reports_router
from banco.funcBancos import criar_tabela


app = FastAPI()
app.add_middleware(
    SessionMiddleware,
    secret_key="super-secret-key-change-me",
    session_cookie="session",
    same_site="lax",
)

app.include_router(frontend_router)
app.include_router(user_router)
app.include_router(project_router)
app.include_router(task_router)
app.include_router(auth_router)
app.include_router(notes_router)
app.include_router(attachments_router)
app.include_router(reports_router)


@app.on_event("startup")
def startup_event():
    criar_tabela()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)