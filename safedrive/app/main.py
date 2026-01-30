import uvicorn
from fastapi import FastAPI, Form, Depends
from fastapi.responses import HTMLResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Configuración limpia de DB
DATABASE_URL = "sqlite:///./safedrive_tfg.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)
    password = Column(String)
    id_card = Column(String) # Asegúrate de que esto esté aquí

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

# RUTAS
@app.get("/")
async def login_page(): return FileResponse(STATIC_DIR / "login.html")

@app.get("/register")
async def register_page(): return FileResponse(STATIC_DIR / "register.html")

@app.get("/home")
async def home_page(): return FileResponse(STATIC_DIR / "index.html")

@app.get("/gui/{module}")
async def load_gui(module: str): return FileResponse(STATIC_DIR / f"{module}_gui.html")

# APIS
@app.post("/api/register")
async def api_register(user: str = Form(...), pw: str = Form(...), card: str = Form(...), db: Session = Depends(get_db)):
    try:
        nuevo = User(username=user, password=pw, id_card=card)
        db.add(nuevo)
        db.commit()
        return RedirectResponse(url="/", status_code=303)
    except Exception as e:
        return HTMLResponse(f"<h2>Error en registro: {e}</h2>")

@app.post("/api/login")
async def api_login(user: str = Form(...), pw: str = Form(...), db: Session = Depends(get_db)):
    # Buscamos al usuario
    u = db.query(User).filter(User.username == user, User.password == pw).first()
    if u:
        return RedirectResponse(url="/home", status_code=303)
    return HTMLResponse("<h2>Usuario o clave incorrectos</h2><a href='/'>Volver</a>")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)