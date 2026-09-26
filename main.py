import secrets
import string
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, HttpUrl
from sqlalchemy.orm import Session
from database import get_db, URLModel

app = FastAPI(
    title="URLClov - Encurtador de URL",
    description="API para encurtamento e redirecionamento de links.",
    version="1.0.0"
)

class URLCreate(BaseModel):
    target_url: HttpUrl

class URLResponse(BaseModel):
    short_code: str
    original_url: str
    clicks: int

    model_config = ConfigDict(from_attributes=True)

def generate_short_code(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(secrets.choice(chars) for _ in range(length))


@app.post("/shorten", response_model=URLResponse, status_code=status.HTTP_201_CREATED)
def shorten_url(payload: URLCreate, db: Session = Depends(get_db)):
    
    for _ in range(5):
        code = generate_short_code()
        if not db.query(URLModel).filter(URLModel.short_code == code).first():
            break
    else:
        raise HTTPException(status_code=500, detail="Erro ao gerar código único.")

    db_url = URLModel(short_code=code, original_url=str(payload.target_url))
    db.add(db_url)
    db.commit()
    db.refresh(db_url)
    return db_url


@app.get("/{short_code}")
def redirect_to_url(short_code: str, db: Session = Depends(get_db)):
    db_url = db.query(URLModel).filter(URLModel.short_code == short_code).first()
    if not db_url:
        raise HTTPException(status_code=404, detail="URL não encontrada.")
    

    db_url.clicks += 1
    db.commit()

    return RedirectResponse(url=db_url.original_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@app.get("/stats/{short_code}", response_model=URLResponse)
def get_stats(short_code: str, db: Session = Depends(get_db)):
    db_url = db.query(URLModel).filter(URLModel.short_code == short_code).first()
    if not db_url:
        raise HTTPException(status_code=404, detail="URL não encontrada.")
    return db_url