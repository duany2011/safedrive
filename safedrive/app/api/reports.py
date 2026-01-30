from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean, func
from sqlalchemy.orm import Session
from app.core.database import Base, get_db
from app.models.users import User
from app.api.vehicles import Vehicle # Importamos para calcular la multa
from datetime import datetime

# --- 1. MODELO DE REPORTES ---
class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    reporter_id = Column(Integer, ForeignKey("users.id")) # Quien denuncia
    target_user_id = Column(Integer, ForeignKey("users.id")) # El presunto estafador
    
    reason = Column(String) # Motivo: Producto falso, estafa, etc.
    evidence_url = Column(String, nullable=True) # Foto de la prueba
    is_validated = Column(Boolean, default=False) # ¿Fue revisado por la app?
    created_at = Column(DateTime, default=datetime.now)

# --- 2. LÓGICA DE LA API (Baneo Automático) ---
router = APIRouter()

@router.post("/denunciar")
async def crear_reporte(
    reporter_id: int,
    target_user_id: int,
    motivo: str = Form(...),
    db: Session = Depends(get_db)
):
    # 1. Registrar la denuncia
    nuevo_reporte = Report(
        reporter_id=reporter_id,
        target_user_id=target_user_id,
        reason=motivo,
        is_validated=True # En este ejemplo, los validamos automáticamente
    )
    db.add(nuevo_reporte)
    db.commit()

    # 2. Contar reportes válidos del usuario denunciado
    conteo = db.query(Report).filter(
        Report.target_user_id == target_user_id, 
        Report.is_validated == True
    ).count()

    # 3. Lógica de baneo automático (Umbral de 5 reportes)
    if conteo >= 5:
        usuario_estafador = db.query(User).filter(User.id == target_user_id).first()
        
        if usuario_estafador.status != "BANNED_PERMANENT":
            # Cambiar estado a bloqueado
            usuario_estafador.status = "BANNED_PERMANENT"
            usuario_estafador.is_active = False
            
            # Calcular Penalización Costosa:
            # Buscamos su artículo más caro y la multa será el 50% de ese valor
            articulo_caro = db.query(func.max(Vehicle.price)).filter(Vehicle.owner_id == target_user_id).scalar()
            
            # Si no tiene vehículos, multa base de $1,000, si tiene, el 50% del valor
            multa = (articulo_caro * 0.50) if articulo_caro else 1000.0
            usuario_estafador.penalty_balance = multa
            
            db.commit()
            return {
                "status": "BLOQUEO_AUTOMATICO",
                "message": "El usuario ha alcanzado 5 reportes. Se ha aplicado baneo permanente.",
                "multa_aplicada": f"${multa}"
            }

    return {"message": "Reporte recibido. Gracias por ayudar a mantener la comunidad segura."}