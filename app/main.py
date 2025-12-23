from fastapi import FastAPI
from app.api import auth, jobs, resumes
# cors
from fastapi.middleware.cors import CORSMiddleware
from app.db.session import engine
from app.db import models


app = FastAPI(
    title="SmartHire AI",
    version="1.0.0"
)

models.Base.metadata.create_all(bind=engine)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "SmartHire AI backend running 🚀"}

app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(jobs.router, prefix="/jobs", tags=["Jobs"])
app.include_router(resumes.router, prefix="/resumes", tags=["Resumes"])
