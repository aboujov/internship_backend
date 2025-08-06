from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.auth.jwt_handler import create_access_token
from app.auth.utils import verify_password
from app import  models, database
from app.crud import users

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = users.get_user_by_username(db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
        
    token = create_access_token({
        "sub": user.username,
        "role": {
            "name": user.role.name,
            "access": user.role.access_list
        }
    })
    return {"access_token": token, "token_type": "bearer"}
