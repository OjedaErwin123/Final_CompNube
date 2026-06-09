from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.models import Medico
from app.schemas.schemas import MedicoCreate, MedicoUpdate, MedicoResponse
from typing import List

router = APIRouter(prefix="/medicos", tags=["Médicos"])

@router.post("/", response_model=MedicoResponse, status_code=201)
def crear_medico(medico: MedicoCreate, db: Session = Depends(get_db)):
    db_medico = db.query(Medico).filter(Medico.matricula == medico.matricula).first()
    if db_medico:
        raise HTTPException(status_code=400, detail="Matrícula ya registrada")
    nuevo = Medico(**medico.model_dump())
    db.add(nuevo)
    db.commit()
    db.refresh(nuevo)
    return nuevo

@router.get("/", response_model=List[MedicoResponse])
def listar_medicos(db: Session = Depends(get_db)):
    return db.query(Medico).all()

@router.get("/{medico_id}", response_model=MedicoResponse)
def obtener_medico(medico_id: int, db: Session = Depends(get_db)):
    medico = db.query(Medico).filter(Medico.id == medico_id).first()
    if not medico:
        raise HTTPException(status_code=404, detail="Médico no encontrado")
    return medico

@router.put("/{medico_id}", response_model=MedicoResponse)
def actualizar_medico(medico_id: int, datos: MedicoUpdate, db: Session = Depends(get_db)):
    medico = db.query(Medico).filter(Medico.id == medico_id).first()
    if not medico:
        raise HTTPException(status_code=404, detail="Médico no encontrado")
    for key, value in datos.model_dump(exclude_unset=True).items():
        setattr(medico, key, value)
    db.commit()
    db.refresh(medico)
    return medico

@router.delete("/{medico_id}", status_code=204)
def eliminar_medico(medico_id: int, db: Session = Depends(get_db)):
    medico = db.query(Medico).filter(Medico.id == medico_id).first()
    if not medico:
        raise HTTPException(status_code=404, detail="Médico no encontrado")
    db.delete(medico)
    db.commit()
