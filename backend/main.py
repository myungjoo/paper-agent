from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
from typing import List

from .database import engine, Base, get_db
from . import models, schemas
from .scheduler import start_scheduler, shutdown_scheduler, job_pipeline
from .config import get_settings

# Create tables
models.Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    start_scheduler()
    yield
    # Shutdown
    shutdown_scheduler()

app = FastAPI(title="Paper Agent API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/papers", response_model=List[schemas.Paper])
def get_papers(skip: int = 0, limit: int = 50, relevant_only: bool = False, db: Session = Depends(get_db)):
    query = db.query(models.Paper)
    if relevant_only:
        query = query.filter(models.Paper.is_relevant == True)
    
    # Order by relevance score desc, then date desc
    papers = query.order_by(models.Paper.relevance_score.desc(), models.Paper.published_date.desc()).offset(skip).limit(limit).all()
    return papers

@app.get("/papers/{paper_id}", response_model=schemas.Paper)
def get_paper(paper_id: int, db: Session = Depends(get_db)):
    paper = db.query(models.Paper).filter(models.Paper.id == paper_id).first()
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper

@app.post("/trigger")
def trigger_pipeline(background_tasks: BackgroundTasks):
    """
    Manually triggers the pipeline in the background.
    """
    background_tasks.add_task(job_pipeline)
    return {"message": "Pipeline triggered in background"}

@app.get("/settings", response_model=List[schemas.SettingUpdate])
def get_settings_api(db: Session = Depends(get_db)):
    settings = db.query(models.Setting).all()
    # If empty, return defaults (mock for now or implement seed)
    if not settings:
        return []
    return [schemas.SettingUpdate(key=s.key, value=s.value) for s in settings]

@app.post("/settings", response_model=schemas.SettingUpdate)
def update_setting(setting: schemas.SettingUpdate, db: Session = Depends(get_db)):
    db_setting = db.query(models.Setting).filter(models.Setting.key == setting.key).first()
    if db_setting:
        db_setting.value = setting.value
    else:
        db_setting = models.Setting(key=setting.key, value=setting.value)
        db.add(db_setting)
    
    db.commit()
    db.refresh(db_setting)
    return schemas.SettingUpdate(key=db_setting.key, value=db_setting.value)

