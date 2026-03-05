from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .db import get_db
from .models import project as models
from . import schemas

router = APIRouter()

# --- PROJE ROTALARI ---

@router.post("/projects/", response_model=schemas.Project)
def create_project(project: schemas.ProjectCreate, db: Session = Depends(get_db)):
    # Veritabanına yeni projeyi klasör yoluyla birlikte kaydediyoruz
    db_project = models.Project(
        name=project.name, 
        description=project.description,
        folder_path=project.folder_path
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

@router.get("/projects/", response_model=List[schemas.Project])
def read_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Tüm projeleri listeleme rotası
    projects = db.query(models.Project).offset(skip).limit(limit).all()
    return projects

@router.get("/projects/{project_id}", response_model=schemas.Project)
def read_project(project_id: int, db: Session = Depends(get_db)):
    # Tekil proje detayını getirme
    db_project = db.query(models.Project).filter(models.Project.id == project_id).first()
    if db_project is None:
        raise HTTPException(status_code=404, detail="Proje bulunamadı")
    return db_project

# --- HATA (ISSUE) ROTALARI ---

@router.post("/issues/", response_model=schemas.Issue)
def create_issue(issue: schemas.IssueCreate, db: Session = Depends(get_db)):
    # Yeni bir hata kaydı oluşturma
    db_issue = models.Issue(**issue.model_dump())
    db.add(db_issue)
    db.commit()
    db.refresh(db_issue)
    return db_issue

@router.get("/issues/", response_model=List[schemas.Issue])
def read_issues(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Tüm hataları listeleme
    issues = db.query(models.Issue).offset(skip).limit(limit).all()
    return issues