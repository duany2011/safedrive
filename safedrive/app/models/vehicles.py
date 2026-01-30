from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    
    # --- Información del Vehículo ---
    type = Column(String)           # Carro, Moto, Camioneta
    brand = Column(String)          # Marca
    model = Column(String)          # Modelo
    year = Column(Integer)
    price = Column(Float)           # Precio de venta o base de alquiler
    description = Column(String)
    
    # --- Datos Técnicos para evitar fraudes ---
    vin_number = Column(String, unique=True, index=True) # ID Único del Chasis
    mileage = Column(Integer)        # Kilometraje actual
    condition = Column(String)      # Nuevo / Usado
    
    # --- Estado y Media ---
    photo_url = Column(String, nullable=True)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

    # Relaciones
    owner = relationship("User", back_populates="vehicles")