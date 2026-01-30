from sqlalchemy import Column, Integer, String, Float, ForeignKey, Boolean, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class Part(Base):
    __tablename__ = "parts"

    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("users.id"))
    
    # Información básica
    name = Column(String)           # Ej: Disco de Freno
    brand = Column(String)          # Ej: Brembo
    part_number = Column(String)    # Código OEM / Fabricante
    price = Column(Float)
    
    # --- Especificaciones Técnicas (El corazón de tu TFG) ---
    width_mm = Column(Float)        # Ancho
    height_mm = Column(Float)       # Alto
    depth_mm = Column(Float)        # Grosor/Profundidad
    weight_kg = Column(Float)       # Peso
    material = Column(String)       # Ej: Cerámica, Fibra de Carbono
    compatibility_vin = Column(String) # Para qué chasis es compatible
    
    # Estado y Fotos
    condition = Column(String)      # Nuevo o Usado
    is_available = Column(Boolean, default=True)
    photo_url = Column(String)
    created_at = Column(DateTime, default=datetime.now)

    # Relación con el usuario (vendedor)
    seller = relationship("User")