from typing import Generic, List, Optional, Type, TypeVar, Any
import uuid

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from backend.app.db.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: Session):
        self.model = model
        self.db = db

    def get(self, id: Any) -> Optional[ModelType]:
        return self.db.get(self.model, id)

    def get_multi(self, *, skip: int = 0, limit: int = 100) -> List[ModelType]:
        query = select(self.model).offset(skip).limit(limit)
        return list(self.db.scalars(query).all())

    def create(self, *, obj_in: Any) -> ModelType:
        # This is a simplified version, usually we use Pydantic schemas for obj_in
        db_obj = self.model(**obj_in) if isinstance(obj_in, dict) else obj_in
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def update(self, *, db_obj: ModelType, obj_in: Any) -> ModelType:
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)
            
        for field in update_data:
            if hasattr(db_obj, field):
                setattr(db_obj, field, update_data[field])
        
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def remove(self, *, id: Any) -> ModelType:
        obj = self.db.get(self.model, id)
        self.db.delete(obj)
        self.db.commit()
        return obj
