from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from ..db import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    description = Column(String)
    folder_path = Column(String, nullable=True)  # Proje kodlarının yolu burada saklanacak

    issues = relationship("Issue", back_populates="project")

class Issue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    rule_id = Column(String)
    file_path = Column(String)
    line_number = Column(Integer)
    severity = Column(String)
    description = Column(String)
    status = Column(String, default="Open")

    project = relationship("Project", back_populates="issues")