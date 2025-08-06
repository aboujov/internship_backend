from fastapi import FastAPI
from app.routes import roles, users, auth, ai
from app import models, database
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
models.Base.metadata.create_all(bind=database.engine)
app.include_router(roles.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(ai.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)