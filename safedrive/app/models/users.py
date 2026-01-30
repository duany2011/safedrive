from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    
    # --- Seguridad y KYC (Identidad) ---
    full_name = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    is_verified_seller = Column(Boolean, default=False) # True solo tras subir DNI
    
    # --- Sistema de Castigo (Anti-Fraude) ---
    status = Column(String, default="ACTIVE") # ACTIVE, BANNED_PERMANENT
    penalty_balance = Column(Float, default=0.0) # La multa costosa por estafa
    
    # --- Auditoría ---
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)

    # --- Relaciones ---
    # Esto permite que desde el usuario accedas a todo lo que ha publicado
    vehicles = relationship("Vehicle", back_populates="owner")
    parts = relationship("Part", back_populates="seller")
    rentals = relationship("Rental", foreign_keys="[Rental.client_id]")