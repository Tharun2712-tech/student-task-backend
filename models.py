from sqlalchemy import Column, Integer, String
from database import Base

class TaskModel(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    status = Column(String, default="Pending")
    priority = Column(String, default="Low")