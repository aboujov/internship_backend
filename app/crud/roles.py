from sqlalchemy.orm import Session
from app import models, schemas


def create_role(db: Session, role: schemas.RoleCreate):
    db_role = models.Role(name=role.name, access_list=role.access_list)
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role

def get_role(db: Session, role_id: int):
    return db.query(models.Role).filter(models.Role.id == role_id).first()

def get_roles(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Role).offset(skip).limit(limit).all()

def update_role(db: Session, role_id: int, updated: schemas.RoleCreate):
    db_role = get_role(db, role_id)
    if not db_role:
        return None
    db_role.name = updated.name
    db_role.access_list = updated.access_list
    db.commit()
    db.refresh(db_role)
    return db_role

def delete_role(db: Session, role_id: int):
    # Check if any user has this role
    users_with_role = db.query(models.User).filter(models.User.role_id == role_id).all()
    if users_with_role:
        return None  # or raise exception if you prefer
    db_role = get_role(db, role_id)
    if not db_role:
        return None
    db.delete(db_role)
    db.commit()
    return db_role
