from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class Rental(Base):
    __tablename__ = "rentals"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    client_id = Column(Integer, ForeignKey("users.id"))
    owner_id = Column(Integer, ForeignKey("users.id")) # El dueño que puso el anuncio
    
    # --- Gestión de Tiempo y Costos ---
    start_date = Column(DateTime, default=datetime.now)
    end_date = Column(DateTime) # Fecha pactada de devolución
    total_price = Column(Float)
    
    # --- Estado del Alquiler y Seguridad ---
    is_active = Column(Boolean, default=True) # False cuando se devuelve el vehículo
    has_damage = Column(Boolean, default=False) # Si el dueño reporta un choque
    damage_fee = Column(Float, default=0.0)    # Monto de la multa por daños
    
    # --- Rastreo en Tiempo Real (Simulado para el TFG) ---
    current_lat = Column(Float, default=18.4861) # Latitud inicial
    current_lng = Column(Float, default=-69.9312) # Longitud inicial

    # Relaciones
    client = relationship("User", foreign_keys=[client_id])
    vehicle = relationship("Vehicle")