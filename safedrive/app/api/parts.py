from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.parts import Part 
from app.models.users import User
import os
import shutil

router = APIRouter()

UPLOAD_DIR_PARTS = "app/static/parts"
os.makedirs(UPLOAD_DIR_PARTS, exist_ok=True)

@router.post("/upload")
async def upload_part(
    name: str = Form(...),
    brand: str = Form(...),
    price: float = Form(...),
    width_mm: float = Form(...),
    height_mm: float = Form(...),
    depth_mm: float = Form(...),
    weight_kg: float = Form(...),
    part_number: str = Form(...),
    seller_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Verificar si el vendedor existe y está verificado
    user = db.query(User).filter(User.id == seller_id).first()
    if not user or not user.is_verified_seller:
        raise HTTPException(
            status_code=403, 
            detail="Solo vendedores verificados con identificación pueden subir piezas."
        )

    # 2. Guardar la foto de la pieza
    file_path = os.path.join(UPLOAD_DIR_PARTS, f"part_{seller_id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 3. Crear el registro en la DB
    new_part = Part(
        name=name, brand=brand, price=price,
        width_mm=width_mm, height_mm=height_mm, depth_mm=depth_mm,
        weight_kg=weight_kg, part_number=part_number,
        seller_id=seller_id, photo_url=file_path
    )
    
    db.add(new_part)
    db.commit()
    db.refresh(new_part)
    
    return {"message": "Pieza publicada con éxito", "part_id": new_part.id}

@router.get("/all")
def list_parts(db: Session = Depends(get_db)):
    return db.query(Part).all()