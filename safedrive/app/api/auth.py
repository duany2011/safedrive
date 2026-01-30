from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.users import User
from app.core.security import get_password_hash, verify_password, create_access_token
import os
import shutil

router = APIRouter()

# Carpeta para guardar fotos de cédulas/identificaciones
UPLOAD_DIR_IDS = "app/static/ids"
os.makedirs(UPLOAD_DIR_IDS, exist_ok=True)

# --- 1. REGISTRO DE USUARIO ---
@router.post("/register")
def register(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    # Verificar si el usuario ya existe
    user_exists = db.query(User).filter(User.email == email).first()
    if user_exists:
        raise HTTPException(status_code=400, detail="Este correo ya está registrado.")
    
    # Crear nuevo usuario con contraseña encriptada
    new_user = User(
        email=email,
        hashed_password=get_password_hash(password),
        is_verified_seller=False, # Empieza sin verificar
        status="ACTIVE"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "Usuario creado con éxito", "user_id": new_user.id}

# --- 2. LOGIN (Genera el Token) ---
@router.post("/login")
def login(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    
    # Verificar si existe, si la clave es correcta y si NO está baneado
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas.")
    
    if user.status == "BANNED_PERMANENT":
        raise HTTPException(
            status_code=403, 
            detail=f"Tu cuenta ha sido bloqueada permanentemente. Multa pendiente: ${user.penalty_balance}"
        )

    # Crear el token de acceso
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# --- 3. VERIFICACIÓN DE IDENTIDAD (KYC) ---
@router.post("/verify-identity/{user_id}")
async def verify_identity(
    user_id: int, 
    full_name: str = Form(...),
    phone: str = Form(...),
    file: UploadFile = File(...), 
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    # Guardar la foto del documento físicamente
    file_path = os.path.join(UPLOAD_DIR_IDS, f"id_{user_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Actualizar datos del usuario
    user.full_name = full_name
    user.phone = phone
    user.is_verified_seller = True # En una app real, esto lo haría un Admin tras revisar la foto
    
    db.commit()
    return {"message": "Identidad verificada. Ahora puedes publicar vehículos y piezas."}