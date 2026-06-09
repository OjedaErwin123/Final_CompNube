from fastapi import FastAPI
from app.config import settings
from app.models.models import Base
from app.database import engine
from app.routers import pacientes, medicos, citas

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Sistema de gestión de pacientes y citas médicas"
)

app.include_router(pacientes.router)
app.include_router(medicos.router)
app.include_router(citas.router)

@app.get("/")
def root():
    return {"mensaje": "Clínica API funcionando", "version": settings.APP_VERSION}

@app.get("/health")
def health():
    return {"status": "ok"}
