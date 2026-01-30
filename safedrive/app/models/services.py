from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class ServiceRequest(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("users.id"))
    mechanic_id = Column(Integer, ForeignKey("users.id"), nullable=True) # Se llena cuando un mecánico acepta
    
    # --- Detalles del Trabajo ---
    service_type = Column(String)     # Ej: Cambio de frenos, Revisión motor, Grúa
    description = Column(String)      # Lo que el cliente reporta
    status = Column(String, default="PENDING") # PENDING, IN_PROGRESS, COMPLETED, CANCELLED
    
    # --- Costos y Calidad ---
    price_estimate = Column(Float, default=0.0)
    rating = Column(Integer, default=0) # Calificación del 1 al 5 tras terminar
    review_comment = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.now)

    # Relaciones
    client = relationship("User", foreign_keys=[client_id])
    mechanic = relationship("User", foreign_keys=[mechanic_id])