from typing import Any, Generic, List, Optional, Type, TypeVar

from sqlalchemy.orm import Session

from src.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)

class BaseRepository(Generic[ModelType]):
    """
    Type-safe Base Repository for IGTR data access.
    Abstracts CRUD operations away from SQLAlchemy session complexities.
    """
    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get(self, session: Session, id: Any) -> Optional[ModelType]:
        return session.query(self.model).filter(self.model.id == id).first()

    def get_all(self, session: Session, skip: int = 0, limit: int = 100) -> List[ModelType]:
        return session.query(self.model).offset(skip).limit(limit).all()

    def create(self, session: Session, obj_in: ModelType) -> ModelType:
        session.add(obj_in)
        session.flush()
        session.refresh(obj_in)
        return obj_in

    def update(self, session: Session, db_obj: ModelType, update_data: dict) -> ModelType:
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        session.add(db_obj)
        session.flush()
        session.refresh(db_obj)
        return db_obj

    def remove(self, session: Session, id: Any) -> Optional[ModelType]:
        obj = session.query(self.model).get(id)
        if obj:
            session.delete(obj)
            session.flush()
        return obj
