from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.core.security import get_current_user
from app.db.models import Resume, Job
from app.services.resume_parser import extract_text_from_pdf
from app.services.ml_service import score_resume

router = APIRouter()
@router.post("/upload/{job_id}")
def upload_resume(
    job_id: int,
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    print("✅ Upload API hit")
    print("Filename:", file.filename)
    print("User ID:", user_id)
    print("Job ID:", job_id)

    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        print("❌ Job not found")
        return {"error": "Job not found"}

    # Extract text (this will log)
    resume_text = extract_text_from_pdf(file)
    print("Resume text length (chars):", len(resume_text))

    if not resume_text.strip():
        print("❌ No text extracted -> returning error to frontend")
        return {"error": "Could not extract text from resume. Please upload a text-based or clear scanned PDF."}

    # ML scoring — add logs
    print("▶️ calling ML scorer now")
    score = score_resume(resume_text, job.description)
    print("🔥 Score computed:", score)

    # Save to DB
    resume = Resume(user_id=user_id, job_id=job_id, score=score)
    db.add(resume)
    db.commit()
    db.refresh(resume)
    print("💾 Resume row saved id:", resume.id)

    return {"score": score, "message": "Resume uploaded and scored"}
