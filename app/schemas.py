from pydantic import BaseModel
from typing import List, Optional

class RoleCreate(BaseModel):
    name: str
    access_list: List[str]

class RoleOut(RoleCreate):
    id: int
    name: str
    access_list: List[str]

    class Config:
        orm_mode = True

class UserCreate(BaseModel):
    username: str
    password: str
    role_id: int

class UserOut(BaseModel):
    id: int
    username: str
    role: Optional[RoleOut]
    class Config:
        orm_mode = True

class Config:
    from_attributes = True

class RoleUpdate(BaseModel):
    name: str
    access_list: list[str]
