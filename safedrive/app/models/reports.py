from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    
    # ¿Quién pone la denuncia?
    reporter_id = Column(Integer, ForeignKey("users.id"))
    
    # ¿A quién están denunciando? (El presunto estafador)
    target_user_id = Column(Integer, ForeignKey("users.id"))
    
    # Detalles del reporte
    reason = Column(String)          # Ej: "Producto falso", "No entregó el vehículo"
    description = Column(String)     # Explicación detallada
    evidence_url = Column(String, nullable=True) # Link a la foto de la prueba
    
    # Control del sistema
    is_validated = Column(Boolean, default=False) # Si un admin confirmó que es verdad
    created_at = Column(DateTime, default=datetime.now)

    # Relaciones para saber quién es quién
    reporter = relationship("User", foreign_keys=[reporter_id])
    target = relationship("User", foreign_keys=[target_user_id])