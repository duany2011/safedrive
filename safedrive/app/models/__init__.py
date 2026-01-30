from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from app.core.database import Base

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id"))  # Quién denuncia
    target_user_id = Column(Integer, ForeignKey("users.id")) # El denunciado
    reason = Column(String)  # Ej: "Producto Falso", "VIN Inválido"
    evidence = Column(String) # Link o descripción
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    is_validated = Column(Boolean, default=False) # Solo cuentan si un admin los valida

# Lógica para el baneo automático (esto iría en tu lógica de negocio)
def check_for_ban(user_id, session):
    """
    Esta función cuenta los reportes VALIDADOS. 
    Si llega a 5, marca al usuario como baneado.
    """
    valid_reports = session.query(Report).filter(
        Report.target_user_id == user_id, 
        Report.is_validated == True
    ).count()

    if valid_reports >= 5:
        return True # El usuario debe ser expulsado
    return False