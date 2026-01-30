from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import Session, relationship
from app.core.database import Base, get_db
from app.models.users import User
import os
import shutil
from datetime import datetime

# --- 1. MODELO DE BASE DE DATOS ---
class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    type = Column(String)           # Carro, Moto, Camión
    brand = Column(String)          # Marca
    model = Column(String)          # Modelo
    year = Column(Integer)
    price = Column(Float)
    description = Column(String)
    
    # Especificaciones para evitar fraudes
    vin_number = Column(String, unique=True) # Número de chasis
    mileage = Column(Integer)                 # Kilometraje
    condition = Column(String)               # Nuevo, Usado
    
    photo_url = Column(String)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

# --- 2. LÓGICA DE LA API (Endpoints) ---
router = APIRouter()

UPLOAD_DIR_VEHICLES = "app/static/vehicles"
os.makedirs(UPLOAD_DIR_VEHICLES, exist_ok=True)

@router.post("/publicar")
async def publicar_vehiculo(
    owner_id: int,
    tipo: str = Form(...),
    marca: str = Form(...),
    modelo: str = Form(...),
    año: int = Form(...),
    precio: float = Form(...),
    vin: str = Form(...),
    kilometraje: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # REGLA DE SEGURIDAD: Verificar si el usuario está verificado
    usuario = db.query(User).filter(User.id == owner_id).first()
    
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    if not usuario.is_verified_seller:
        raise HTTPException(
            status_code=403, 
            detail="⚠️ BLOQUEADO: Debes subir tu documento de identidad antes de vender un vehículo."
        )
    
    if usuario.status == "BANNED_PERMANENT":
        raise HTTPException(status_code=403, detail="Cuenta bloqueada por reportes de fraude.")

    # Guardar la foto físicamente
    file_path = os.path.join(UPLOAD_DIR_VEHICLES, f"veh_{owner_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    nuevo_vehiculo = Vehicle(
        owner_id=owner_id,
        type=tipo,
        brand=marca,
        model=modelo,
        year=año,
        price=precio,
        vin_number=vin,
        mileage=kilometraje,
        photo_url=file_path
    )

    db.add(nuevo_vehiculo)
    db.commit()
    return {"message": "Vehículo publicado con éxito", "id": nuevo_vehiculo.id}

@router.get("/listar")
def listar_vehiculos(tipo: str = None, db: Session = Depends(get_db)):
    query = db.query(Vehicle).filter(Vehicle.is_available == True)
    if tipo:
        query = query.filter(Vehicle.type == tipo)
    return query.all()