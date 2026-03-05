from pydantic import ConfigDict, BaseModel
from typing import Optional, List

class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    folder_path: Optional[str] = None # Veritabanına yeni eklediğimiz yol alanı

class ProjectCreate(ProjectBase):
    # Proje oluştururken sadece isim ve açıklama (opsiyonel yol) alıyoruz
    pass

class Project(ProjectBase):
    id: int
    # created_at alanını modelde henüz tanımlamadığımız için buradan sildik
    # Böylece FastAPI hata fırlatmayı bırakacak.
    
    model_config = ConfigDict(from_attributes=True)

class IssueBase(BaseModel):
    project_id: int
    rule_id: str
    file_path: str
    line_number: int
    severity: str
    description: Optional[str] = None
    status: str = "Open"

class IssueCreate(IssueBase):
    pass

class Issue(IssueBase):
    id: int
    
    model_config = ConfigDict(from_attributes=True)