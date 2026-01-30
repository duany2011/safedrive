from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import Session
from app.core.database import Base, get_db
from app.models.users import User
from datetime import datetime

# --- 1. MODELO DE BASE DE DATOS ---
class ServiceRequest(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("users.id"))
    mechanic_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    service_type = Column(String) # Ej: Cambio de aceite, Frenos, Motor
    description = Column(String)
    status = Column(String, default="PENDING") # PENDING, ACTIVE, COMPLETED, CANCELLED
    
    price_estimate = Column(Float, nullable=True)
    rating = Column(Integer, default=0) # 1 a 5 estrellas
    review_comment = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.now)

# --- 2. LÓGICA DE LA API (Endpoints) ---
router = APIRouter()

@router.post("/solicitar")
async def solicitar_servicio(
    client_id: int,
    tipo: str = Form(...),
    descripcion: str = Form(...),
    db: Session = Depends(get_db)
):
    # Verificación de seguridad: Un usuario baneado no puede pedir servicios
    user = db.query(User).filter(User.id == client_id).first()
    if user.status == "BANNED_PERMANENT":
        raise HTTPException(status_code=403, detail="Acceso denegado. Usuario bloqueado.")

    nuevo_servicio = ServiceRequest(
        client_id=client_id,
        service_type=tipo,
        description=descripcion
    )
    db.add(nuevo_servicio)
    db.commit()
    return {"message": "Solicitud enviada a los mecánicos cercanos", "id": nuevo_servicio.id}

@router.put("/cancelar/{service_id}")
async def cancelar_servicio(service_id: int, db: Session = Depends(get_db)):
    servicio = db.query(ServiceRequest).filter(ServiceRequest.id == service_id).first()
    if not servicio:
        raise HTTPException(status_code=404, detail="Servicio no encontrado")
    
    if servicio.status == "ACTIVE":
        raise HTTPException(status_code=400, detail="No se puede cancelar un servicio que ya está en curso.")

    servicio.status = "CANCELLED"
    db.commit()
    return {"message": "Servicio cancelado correctamente"}

@router.post("/finalizar-y-calificar")
async def calificar_servicio(
    service_id: int, 
    puntuacion: int, 
    comentario: str, 
    db: Session = Depends(get_db)
):
    servicio = db.query(ServiceRequest).filter(ServiceRequest.id == service_id).first()
    
    if puntuacion < 1 or puntuacion > 5:
        raise HTTPException(status_code=400, detail="La puntuación debe ser entre 1 y 5.")

    servicio.status = "COMPLETED"
    servicio.rating = puntuacion
    servicio.review_comment = comentario
    
    db.commit()
    return {"message": "Gracias por tu opinión. Esto ayuda a la comunidad."}