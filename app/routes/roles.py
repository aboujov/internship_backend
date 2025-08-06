from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import schemas, database, models
from app.crud import roles

router = APIRouter(prefix="/roles", tags=["roles"])

def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.RoleOut)
def create_role(role: schemas.RoleCreate, db: Session = Depends(get_db)):
    return roles.create_role(db, role)

@router.get("/{role_id}", response_model=schemas.RoleOut)
def read_role(role_id: int, db: Session = Depends(get_db)):
    role = roles.get_role(db, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role

@router.get("/", response_model=list[schemas.RoleOut])
def list_roles(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return roles.get_roles(db, skip, limit)

@router.put("/{role_id}", response_model=schemas.RoleOut)
def update_role(role_id: int, role: schemas.RoleUpdate, db: Session = Depends(get_db)):
    db_role = db.query(models.Role).filter(models.Role.id == role_id).first()
    if not db_role:
        raise HTTPException(status_code=404, detail="Role not found")
    db_role.name = role.name
    db_role.access_list = role.access_list
    db.commit()
    db.refresh(db_role)
    return db_role


@router.delete("/{role_id}", response_model=schemas.RoleOut)
def delete_role(role_id: int, db: Session = Depends(get_db)):
    deleted = roles.delete_role(db, role_id)
    if not deleted:
        raise HTTPException(status_code=400, detail="Cannot delete role: it is assigned to users")
    return deleted