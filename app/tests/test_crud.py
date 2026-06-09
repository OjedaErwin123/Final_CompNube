import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import get_db
from app.models.models import Base

SQLALCHEMY_TEST_URL = "postgresql://postgres:postgres@localhost:5432/clinica_db"

engine_test = create_engine(SQLALCHEMY_TEST_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)

Base.metadata.create_all(bind=engine_test)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

# --- Test 1: Crear paciente ---
def test_crear_paciente():
    response = client.post("/pacientes/", json={
        "nombre": "Juan",
        "apellido": "Perez",
        "ci": "12345678",
        "telefono": "77777777",
        "email": "juan@email.com",
        "fecha_nacimiento": "1990-01-15"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["ci"] == "12345678"
    assert data["nombre"] == "Juan"

# --- Test 2: Listar pacientes ---
def test_listar_pacientes():
    response = client.get("/pacientes/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

# --- Test 3: Crear médico ---
def test_crear_medico():
    response = client.post("/medicos/", json={
        "nombre": "Maria",
        "apellido": "Lopez",
        "especialidad": "Cardiología",
        "matricula": "MED-001"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["matricula"] == "MED-001"

# --- Test 4: Crear cita ---
def test_crear_cita():
    paciente = client.post("/pacientes/", json={
        "nombre": "Ana",
        "apellido": "Gomez",
        "ci": "87654321"
    })
    medico = client.post("/medicos/", json={
        "nombre": "Carlos",
        "apellido": "Ruiz",
        "especialidad": "Pediatría",
        "matricula": "MED-002"
    })
    response = client.post("/citas/", json={
        "paciente_id": paciente.json()["id"],
        "medico_id": medico.json()["id"],
        "fecha_hora": "2026-07-01T10:00:00",
        "motivo": "Control rutinario",
        "estado": "pendiente"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["estado"] == "pendiente"

# --- Test 5: Eliminar paciente ---
def test_eliminar_paciente():
    nuevo = client.post("/pacientes/", json={
        "nombre": "Test",
        "apellido": "Delete",
        "ci": "99999999"
    })
    paciente_id = nuevo.json()["id"]
    response = client.delete(f"/pacientes/{paciente_id}")
    assert response.status_code == 204
    response = client.get(f"/pacientes/{paciente_id}")
    assert response.status_code == 404
