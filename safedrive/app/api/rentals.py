from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import Session, relationship
from app.core.database import Base, get_db
from app.models.users import User
from datetime import datetime, timedelta

# --- 1. MODELO DE BASE DE DATOS (Va en la DB) ---
class Rental(Base):
    __tablename__ = "rentals"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    client_id = Column(Integer, ForeignKey("users.id"))
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime)
    total_price = Column(Float)
    
    is_active = Column(Boolean, default=True)
    has_damage = Column(Boolean, default=False)
    damage_fee = Column(Float, default=0.0)
    
    # Localización GPS simulada
    latitud = Column(Float, default=18.4861) 
    longitud = Column(Float, default=-69.9312)

# --- 2. LÓGICA DE LA API (Endpoints) ---
router = APIRouter()

@router.post("/alquilar")
async def iniciar_alquiler(
    vehicle_id: int,
    client_id: int,
    dias: int,
    precio_dia: float,
    db: Session = Depends(get_db)
):
    # Verificar si el cliente tiene deudas o está baneado
    cliente = db.query(User).filter(User.id == client_id).first()
    
    if cliente.status == "BANNED_PERMANENT":
        raise HTTPException(status_code=403, detail="Usuario baneado por fraude.")
    
    if cliente.penalty_balance > 0:
        raise HTTPException(
            status_code=403, 
            detail=f"Debe pagar su multa de ${cliente.penalty_balance} antes de alquilar."
        )

    # Calcular fecha de entrega y precio
    fecha_entrega = datetime.now() + timedelta(days=dias)
    costo_total = dias * precio_dia

    nuevo_alquiler = Rental(
        vehicle_id=vehicle_id,
        client_id=client_id,
        end_date=fecha_entrega,
        total_price=costo_total
    )

    db.add(nuevo_alquiler)
    db.commit()
    return {
        "status": "Alquiler Exitoso",
        "entrega_programada": fecha_entrega,
        "total": costo_total,
        "gps_tracking": "Activado"
    }

@router.post("/reportar-daño")
async def reportar_daño(rental_id: int, costo_reparacion: float, db: Session = Depends(get_db)):
    alquiler = db.query(Rental).filter(Rental.id == rental_id).first()
    if not alquiler:
        raise HTTPException(status_code=404, detail="Registro no encontrado")

    # Registrar el daño y cobrar al usuario
    alquiler.has_damage = True
    alquiler.damage_fee = costo_reparacion
    alquiler.is_active = False

    usuario = db.query(User).filter(User.id == alquiler.client_id).first()
    usuario.penalty_balance += costo_reparacion # Se suma a su deuda personal
    
    db.commit()
    return {"message": "Daño registrado. El usuario ha sido bloqueado hasta que pague."}

@router.get("/rastrear/{rental_id}")
async def obtener_gps(rental_id: int, db: Session = Depends(get_db)):
    alquiler = db.query(Rental).filter(Rental.id == rental_id).first()
    return {
        "vehiculo_id": alquiler.vehicle_id,
        "lat": alquiler.latitud,
        "lng": alquiler.longitud,
        "tiempo_real": True
    }