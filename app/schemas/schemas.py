from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional

# --- Paciente ---
class PacienteBase(BaseModel):
    nombre: str
    apellido: str
    ci: str
    telefono: Optional[str] = None
    email: Optional[str] = None
    fecha_nacimiento: Optional[date] = None

class PacienteCreate(PacienteBase):
    pass

class PacienteUpdate(BaseModel):
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None

class PacienteResponse(PacienteBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Medico ---
class MedicoBase(BaseModel):
    nombre: str
    apellido: str
    especialidad: str
    matricula: str

class MedicoCreate(MedicoBase):
    pass

class MedicoUpdate(BaseModel):
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    especialidad: Optional[str] = None

class MedicoResponse(MedicoBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# --- Cita ---
class CitaBase(BaseModel):
    paciente_id: int
    medico_id: int
    fecha_hora: datetime
    motivo: Optional[str] = None
    estado: Optional[str] = "pendiente"

class CitaCreate(CitaBase):
    pass

class CitaUpdate(BaseModel):
    fecha_hora: Optional[datetime] = None
    motivo: Optional[str] = None
    estado: Optional[str] = None

class CitaResponse(CitaBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
