from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Preference(Base):
    __tablename__ = "preferences"

    id = Column(Integer, primary_key=True, index=True)
    job_titles = Column(JSON)  # Array of job titles
    locations = Column(JSON)  # Array of locations
    remote_preference = Column(String)  # "Yes"/"No"/"Hybrid"
    requires_sponsorship = Column(Boolean, default=False)
    h1b_transfer_ok = Column(Boolean, default=False)
    experience_level = Column(JSON)  # Array: "Entry"/"Mid"/"Senior"/"Lead"
    job_type = Column(JSON)  # Array: "Full-time"/"Contract"/"Part-time"
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    posted_within_days = Column(Integer, default=7)
    must_have_keywords = Column(JSON)  # Array of required keywords
    nice_to_have_keywords = Column(JSON)  # Array of bonus keywords
    exclude_keywords = Column(JSON)  # Array of exclusion keywords
    company_size_prefs = Column(JSON)  # Array: "Startup"/"Mid-size"/"Enterprise"
    industries = Column(JSON)  # Array of industries
    target_companies = Column(JSON, nullable=True)  # Array of target companies
    exclude_companies = Column(JSON, nullable=True)  # Array of excluded companies
    jobs_per_day = Column(Integer, default=50)
    num_resumes_to_generate = Column(Integer, default=15)
    master_resume_path = Column(String, nullable=True)
    resume_customization_level = Column(String, default="Medium")  # "Light"/"Medium"/"Heavy"
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    company = Column(String, index=True)
    location = Column(String)
    url = Column(String, unique=True)
    description = Column(Text)
    source = Column(String)  # "JSearch"/"Adzuna"
    posted_date = Column(DateTime, nullable=True)
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    requires_sponsorship = Column(Boolean, nullable=True)
    is_remote = Column(Boolean, default=False)
    job_type = Column(String, nullable=True)
    experience_level = Column(String, nullable=True)
    raw_data = Column(JSON)  # Store full API response
    match_score = Column(Float, nullable=True, index=True)
    match_explanation = Column(Text, nullable=True)
    fetched_at = Column(DateTime, default=datetime.utcnow)
    is_duplicate = Column(Boolean, default=False, index=True)
    duplicate_of_id = Column(Integer, ForeignKey('jobs.id'), nullable=True)

    # Relationships
    applications = relationship("Application", back_populates="job")
    duplicate_of = relationship("Job", remote_side=[id], backref="duplicates")


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey('jobs.id'))
    status = Column(String, default="pending", index=True)  # "pending"/"applied"/"rejected"/"interview"/"offer"/"declined"
    resume_path = Column(String, nullable=True)
    cover_letter_path = Column(String, nullable=True)
    applied_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    interview_date = Column(DateTime, nullable=True)
    outcome = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    job = relationship("Job", back_populates="applications")
