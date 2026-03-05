import os
import json
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

# Senin klasör yapındaki mevcut modüller
from app.db import SessionLocal, engine, Base
from app.models.project import Project, Issue
from app.mailer import send_review_report
from app.utils.analyzer import load_rules, smart_analyze 

# Veritabanı tablolarını hazırla
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Statik ve Template yollarını senin yapına göre set ettik
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# --- KURAL YÜKLEME (Kesin Çözüm) ---
# Dosya yolunu çalışma dizinine göre tam buluyoruz
RULES_FILE = os.path.join(os.getcwd(), "cep_rules.csv")
# Eğer üst dizindeyse bir geri gitmeyi dene
if not os.path.exists(RULES_FILE):
    RULES_FILE = os.path.join(os.getcwd(), "..", "cep_rules.csv")

# Analyzer.py içindeki hata bağışıklığı olan fonksiyonu çağırıyoruz
RULES_DB = load_rules(RULES_FILE) 

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

# --- API ENDPOINTLERİ ---

@app.get("/")
async def index(request: Request, db: Session = Depends(get_db)):
    """Ana sayfa: Projeleri listeler."""
    projects = db.query(Project).all()
    return templates.TemplateResponse("index.html", {"request": request, "projects": projects})

@app.post("/projects/")
async def add_project(data: dict, db: Session = Depends(get_db)):
    """JSON ile yeni proje ekler."""
    new_project = Project(
        name=data.get("name"), 
        description=data.get("description"), 
        folder_path=data.get("folder_path")
    )
    db.add(new_project)
    db.commit()
    return {"status": "success"}

@app.get("/project/{project_id}")
async def project_detail(request: Request, project_id: int, db: Session = Depends(get_db)):
    """Detay sayfası: Kodları ve Analiz panelini açar."""
    project = db.query(Project).filter(Project.id == project_id).first()
    return templates.TemplateResponse("project_detail.html", {"request": request, "project": project})

@app.get("/analyze-line")
async def analyze_line_endpoint(content: str):
    """Satırı MISRA/HIS kurallarına göre anlık denetler."""
    if not RULES_DB:
        return JSONResponse(content=[{
            "rule_id": "SİSTEM", 
            "message": "Kural dosyası (CSV) okunamadı! Terminal loglarına bakın.", 
            "severity": "Error"
        }])
    
    findings = smart_analyze(content, RULES_DB)
    return JSONResponse(content=findings)

@app.post("/api/list-files")
async def list_files(data: dict):
    """Windows yollarını düzelterek dosyaları listeler."""
    path = os.path.normpath(data.get("path", "").replace("/", "\\"))
    if not os.path.exists(path):
        return {"status": "error", "message": f"Yol bulunamadı: {path}"}
    files = [{"name": f, "path": os.path.join(path, f)} for f in os.listdir(path) if f.endswith(('.c', '.h'))]
    return {"status": "success", "files": files}

@app.post("/api/read-file")
async def read_file(data: dict):
    """Dosya içeriğini güvenli modda okur."""
    path = os.path.normpath(data.get("path", ""))
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return {"status": "success", "content": f.readlines()}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/get-engineers")
async def get_engineers():
    """Mühendis listesini döner."""
    json_path = os.path.join(os.path.dirname(__file__), "notification_matrix.json")
    if not os.path.exists(json_path):
        # Eğer yolda hata varsa alternatif bir yol dene
        json_path = "app/notification_matrix.json"
        
    with open(json_path, "r", encoding="utf-8", errors="ignore") as f:
        data = json.load(f)
    return data.get("engineers", [])

@app.post("/api/send-unit-report")
async def send_unit_report(data: dict, db: Session = Depends(get_db)):
    """Ahmet Atcı imzasıyla mail raporu gönderir."""
    issues = db.query(Issue).filter(
        Issue.project_id == data['project_id'], 
        Issue.file_path == data['file_path'], 
        Issue.status == "Draft"
    ).all()
    
    if not issues: return {"status": "error", "message": "Hata bulunamadı."}
    
    if send_review_report(file_path=data['file_path'], issues=issues, sender_name="Ahmet Atci"):
        for i in issues: i.status = "Open"
        db.commit()
        return {"status": "success"}
    return {"status": "error", "message": "SMTP hatası."}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)