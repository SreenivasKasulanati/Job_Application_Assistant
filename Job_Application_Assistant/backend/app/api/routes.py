from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime, timedelta

from ..database import get_db, Preference, Job, Application
from ..services import JobFetcher, JobDeduplicator, JobMatcher, ResumeCustomizer
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


# Pydantic models for request/response validation
class PreferenceCreate(BaseModel):
    job_titles: List[str] = Field(default_factory=list)
    locations: List[str] = Field(default_factory=list)
    remote_preference: str = "No"
    requires_sponsorship: bool = False
    h1b_transfer_ok: bool = False
    experience_level: List[str] = Field(default_factory=list)
    job_type: List[str] = Field(default_factory=list)
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    posted_within_days: int = 7
    must_have_keywords: List[str] = Field(default_factory=list)
    nice_to_have_keywords: List[str] = Field(default_factory=list)
    exclude_keywords: List[str] = Field(default_factory=list)
    company_size_prefs: List[str] = Field(default_factory=list)
    industries: List[str] = Field(default_factory=list)
    target_companies: List[str] = Field(default_factory=list)
    exclude_companies: List[str] = Field(default_factory=list)
    jobs_per_day: int = 50
    num_resumes_to_generate: int = 15
    master_resume_path: Optional[str] = None
    resume_customization_level: str = "Medium"


class PreferenceResponse(PreferenceCreate):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class JobResponse(BaseModel):
    id: int
    title: str
    company: str
    location: str
    url: str
    description: str
    source: str
    posted_date: Optional[datetime]
    salary_min: Optional[int]
    salary_max: Optional[int]
    requires_sponsorship: Optional[bool]
    is_remote: bool
    job_type: Optional[str]
    experience_level: Optional[str]
    match_score: Optional[float]
    match_explanation: Optional[str]
    fetched_at: datetime
    is_duplicate: bool

    class Config:
        from_attributes = True


class ApplicationCreate(BaseModel):
    job_id: int
    status: str = "pending"
    resume_path: Optional[str] = None
    cover_letter_path: Optional[str] = None
    applied_at: Optional[datetime] = None
    notes: Optional[str] = None
    interview_date: Optional[datetime] = None
    outcome: Optional[str] = None


class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    resume_path: Optional[str] = None
    cover_letter_path: Optional[str] = None
    applied_at: Optional[datetime] = None
    notes: Optional[str] = None
    interview_date: Optional[datetime] = None
    outcome: Optional[str] = None


class ApplicationResponse(BaseModel):
    id: int
    job_id: int
    status: str
    resume_path: Optional[str]
    cover_letter_path: Optional[str]
    applied_at: Optional[datetime]
    notes: Optional[str]
    interview_date: Optional[datetime]
    outcome: Optional[str]
    created_at: datetime
    updated_at: datetime
    job: JobResponse

    class Config:
        from_attributes = True


# Preferences endpoints
@router.post("/preferences", response_model=PreferenceResponse)
def create_or_update_preferences(
    preferences: PreferenceCreate,
    db: Session = Depends(get_db)
):
    """Create or update user preferences"""
    try:
        # Check if preferences already exist
        existing = db.query(Preference).first()

        if existing:
            # Update existing preferences
            for key, value in preferences.dict().items():
                setattr(existing, key, value)
            existing.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(existing)
            return existing
        else:
            # Create new preferences
            db_pref = Preference(**preferences.dict())
            db.add(db_pref)
            db.commit()
            db.refresh(db_pref)
            return db_pref

    except Exception as e:
        logger.error(f"Error saving preferences: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/preferences", response_model=PreferenceResponse)
def get_preferences(db: Session = Depends(get_db)):
    """Get current preferences"""
    pref = db.query(Preference).first()
    if not pref:
        raise HTTPException(status_code=404, detail="Preferences not found")
    return pref


# Job fetching endpoints
@router.post("/fetch-jobs")
async def fetch_jobs(db: Session = Depends(get_db)):
    """Fetch jobs from all sources"""
    try:
        # Get preferences
        pref = db.query(Preference).first()
        if not pref:
            raise HTTPException(status_code=400, detail="Please set preferences first")

        # Convert preferences to dict
        pref_dict = {
            "job_titles": pref.job_titles or [],
            "locations": pref.locations or [],
            "remote_preference": pref.remote_preference,
            "requires_sponsorship": pref.requires_sponsorship,
            "h1b_transfer_ok": pref.h1b_transfer_ok,
            "experience_level": pref.experience_level or [],
            "job_type": pref.job_type or [],
            "salary_min": pref.salary_min,
            "salary_max": pref.salary_max,
            "posted_within_days": pref.posted_within_days,
            "must_have_keywords": pref.must_have_keywords or [],
            "nice_to_have_keywords": pref.nice_to_have_keywords or [],
            "exclude_keywords": pref.exclude_keywords or [],
            "company_size_prefs": pref.company_size_prefs or [],
            "industries": pref.industries or [],
            "target_companies": pref.target_companies or [],
            "exclude_companies": pref.exclude_companies or [],
        }

        # Fetch jobs
        logger.info("Creating JobFetcher...")
        fetcher = JobFetcher()
        logger.info("Fetching jobs from APIs...")
        jobs = await fetcher.fetch_jobs(pref_dict)
        logger.info(f"Fetched {len(jobs)} jobs from APIs")

        if not jobs:
            return {
                "status": "success",
                "message": "No jobs found",
                "total_fetched": 0,
                "unique_jobs": 0,
                "duplicates": 0
            }

        # Deduplicate
        logger.info("Deduplicating jobs...")
        deduplicator = JobDeduplicator()
        unique_jobs, num_duplicates = deduplicator.deduplicate(jobs)
        logger.info(f"Deduplicated: {len(unique_jobs)} unique jobs")

        # Compute match scores
        logger.info("Computing match scores...")
        matcher = JobMatcher()
        logger.info("JobMatcher created, computing matches...")
        scored_jobs = matcher.compute_matches(unique_jobs, pref_dict)
        logger.info(f"Match scores computed for {len(scored_jobs)} jobs")

        # Limit to jobs_per_day
        scored_jobs = scored_jobs[:pref.jobs_per_day]

        # Save to database
        saved_count = 0
        for job_data in scored_jobs:
            try:
                # Check if job already exists (by URL)
                existing = db.query(Job).filter(Job.url == job_data["url"]).first()
                if existing:
                    # Update match score if better
                    if job_data["match_score"] > (existing.match_score or 0):
                        existing.match_score = job_data["match_score"]
                        existing.match_explanation = job_data["match_explanation"]
                    continue

                # Create new job
                db_job = Job(
                    title=job_data["title"],
                    company=job_data["company"],
                    location=job_data["location"],
                    url=job_data["url"],
                    description=job_data["description"],
                    source=job_data["source"],
                    posted_date=job_data.get("posted_date"),
                    salary_min=job_data.get("salary_min"),
                    salary_max=job_data.get("salary_max"),
                    requires_sponsorship=job_data.get("requires_sponsorship"),
                    is_remote=job_data["is_remote"],
                    job_type=job_data.get("job_type"),
                    experience_level=job_data.get("experience_level"),
                    raw_data=job_data.get("raw_data", {}),
                    match_score=job_data["match_score"],
                    match_explanation=job_data["match_explanation"]
                )
                db.add(db_job)
                saved_count += 1

            except Exception as e:
                logger.error(f"Error saving job: {e}")
                continue

        db.commit()

        return {
            "status": "success",
            "message": f"Successfully fetched and saved jobs",
            "total_fetched": len(jobs),
            "unique_jobs": len(unique_jobs),
            "duplicates": num_duplicates,
            "saved": saved_count,
            "top_match_score": scored_jobs[0]["match_score"] if scored_jobs else 0
        }

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        logger.error(f"Error fetching jobs: {e}")
        logger.error(f"Full traceback:\n{error_details}")
        raise HTTPException(status_code=500, detail=str(e))


# Jobs endpoints
@router.get("/jobs", response_model=List[JobResponse])
def get_jobs(
    skip: int = 0,
    limit: int = 100,
    min_score: Optional[float] = None,
    source: Optional[str] = None,
    is_remote: Optional[bool] = None,
    company: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all jobs with optional filters"""
    query = db.query(Job).filter(Job.is_duplicate == False)

    if min_score is not None:
        query = query.filter(Job.match_score >= min_score)
    if source:
        query = query.filter(Job.source == source)
    if is_remote is not None:
        query = query.filter(Job.is_remote == is_remote)
    if company:
        query = query.filter(Job.company.ilike(f"%{company}%"))

    jobs = query.order_by(Job.match_score.desc()).offset(skip).limit(limit).all()
    return jobs


@router.get("/jobs/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Get specific job by ID"""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


# Resume generation endpoints
@router.post("/jobs/{job_id}/generate-resume")
def generate_resume(job_id: int, db: Session = Depends(get_db)):
    """Generate customized resume for a specific job"""
    try:
        # Get job
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        # Get preferences
        pref = db.query(Preference).first()
        if not pref or not pref.master_resume_path:
            raise HTTPException(status_code=400, detail="Master resume not uploaded")

        # Generate resume
        customizer = ResumeCustomizer()

        job_dict = {
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "description": job.description,
            "requires_sponsorship": pref.requires_sponsorship
        }

        resume_path = customizer.customize_resume(
            job=job_dict,
            master_resume_path=pref.master_resume_path,
            customization_level=pref.resume_customization_level
        )

        if not resume_path:
            raise HTTPException(status_code=500, detail="Failed to generate resume")

        # Create or update application record
        application = db.query(Application).filter(Application.job_id == job_id).first()
        if application:
            application.resume_path = resume_path
            application.updated_at = datetime.utcnow()
        else:
            application = Application(
                job_id=job_id,
                resume_path=resume_path,
                status="pending"
            )
            db.add(application)

        db.commit()

        return {
            "status": "success",
            "message": "Resume generated successfully",
            "resume_path": resume_path
        }

    except Exception as e:
        logger.error(f"Error generating resume: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/jobs/generate-resumes")
async def generate_resumes_batch(
    job_ids: List[int],
    db: Session = Depends(get_db)
):
    """Generate resumes for multiple jobs"""
    try:
        # Get preferences
        pref = db.query(Preference).first()
        if not pref or not pref.master_resume_path:
            raise HTTPException(status_code=400, detail="Master resume not uploaded")

        customizer = ResumeCustomizer()
        results = []

        for job_id in job_ids:
            try:
                job = db.query(Job).filter(Job.id == job_id).first()
                if not job:
                    results.append({"job_id": job_id, "status": "error", "message": "Job not found"})
                    continue

                job_dict = {
                    "title": job.title,
                    "company": job.company,
                    "location": job.location,
                    "description": job.description,
                    "requires_sponsorship": pref.requires_sponsorship
                }

                resume_path = customizer.customize_resume(
                    job=job_dict,
                    master_resume_path=pref.master_resume_path,
                    customization_level=pref.resume_customization_level
                )

                if resume_path:
                    # Create or update application
                    application = db.query(Application).filter(Application.job_id == job_id).first()
                    if application:
                        application.resume_path = resume_path
                        application.updated_at = datetime.utcnow()
                    else:
                        application = Application(
                            job_id=job_id,
                            resume_path=resume_path,
                            status="pending"
                        )
                        db.add(application)

                    results.append({
                        "job_id": job_id,
                        "status": "success",
                        "resume_path": resume_path
                    })
                else:
                    results.append({
                        "job_id": job_id,
                        "status": "error",
                        "message": "Failed to generate resume"
                    })

            except Exception as e:
                logger.error(f"Error generating resume for job {job_id}: {e}")
                results.append({
                    "job_id": job_id,
                    "status": "error",
                    "message": str(e)
                })

        db.commit()

        success_count = sum(1 for r in results if r["status"] == "success")

        return {
            "status": "completed",
            "total": len(job_ids),
            "success": success_count,
            "failed": len(job_ids) - success_count,
            "results": results
        }

    except Exception as e:
        logger.error(f"Error in batch resume generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Applications endpoints
@router.post("/applications", response_model=ApplicationResponse)
def create_application(
    application: ApplicationCreate,
    db: Session = Depends(get_db)
):
    """Create a new application record"""
    try:
        db_app = Application(**application.dict())
        db.add(db_app)
        db.commit()
        db.refresh(db_app)
        return db_app

    except Exception as e:
        logger.error(f"Error creating application: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/applications", response_model=List[ApplicationResponse])
def get_applications(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all applications with optional status filter"""
    query = db.query(Application)

    if status:
        query = query.filter(Application.status == status)

    applications = query.order_by(Application.created_at.desc()).offset(skip).limit(limit).all()
    return applications


@router.put("/applications/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: int,
    application_update: ApplicationUpdate,
    db: Session = Depends(get_db)
):
    """Update an application"""
    try:
        app = db.query(Application).filter(Application.id == application_id).first()
        if not app:
            raise HTTPException(status_code=404, detail="Application not found")

        # Update fields
        for key, value in application_update.dict(exclude_unset=True).items():
            setattr(app, key, value)

        app.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(app)
        return app

    except Exception as e:
        logger.error(f"Error updating application: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# Statistics endpoint
@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    try:
        # Date 30 days ago
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)

        # Total jobs fetched (last 30 days)
        total_jobs = db.query(Job).filter(
            Job.fetched_at >= thirty_days_ago,
            Job.is_duplicate == False
        ).count()

        # Total applications
        total_applications = db.query(Application).count()

        # Applications by status
        status_counts = {}
        for status in ["pending", "applied", "rejected", "interview", "offer", "declined"]:
            count = db.query(Application).filter(Application.status == status).count()
            status_counts[status] = count

        # Top companies (by number of jobs)
        top_companies = db.query(Job.company, db.func.count(Job.id).label('count'))\
            .filter(Job.is_duplicate == False)\
            .group_by(Job.company)\
            .order_by(db.func.count(Job.id).desc())\
            .limit(10)\
            .all()

        # Top locations
        top_locations = db.query(Job.location, db.func.count(Job.id).label('count'))\
            .filter(Job.is_duplicate == False)\
            .group_by(Job.location)\
            .order_by(db.func.count(Job.id).desc())\
            .limit(10)\
            .all()

        # Source breakdown
        source_counts = db.query(Job.source, db.func.count(Job.id).label('count'))\
            .filter(Job.is_duplicate == False)\
            .group_by(Job.source)\
            .all()

        # Recent jobs
        recent_jobs = db.query(Job)\
            .filter(Job.is_duplicate == False)\
            .order_by(Job.fetched_at.desc())\
            .limit(5)\
            .all()

        # Recent applications
        recent_applications = db.query(Application)\
            .order_by(Application.created_at.desc())\
            .limit(5)\
            .all()

        return {
            "total_jobs_30_days": total_jobs,
            "total_applications": total_applications,
            "status_counts": status_counts,
            "top_companies": [{"company": c, "count": count} for c, count in top_companies],
            "top_locations": [{"location": l, "count": count} for l, count in top_locations],
            "source_counts": [{"source": s, "count": count} for s, count in source_counts],
            "recent_jobs": [
                {
                    "id": j.id,
                    "title": j.title,
                    "company": j.company,
                    "match_score": j.match_score,
                    "fetched_at": j.fetched_at
                }
                for j in recent_jobs
            ],
            "recent_applications": [
                {
                    "id": a.id,
                    "job_id": a.job_id,
                    "status": a.status,
                    "created_at": a.created_at
                }
                for a in recent_applications
            ]
        }

    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
