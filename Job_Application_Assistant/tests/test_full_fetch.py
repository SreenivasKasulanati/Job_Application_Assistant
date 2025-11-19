import asyncio
import sys
import traceback
sys.path.insert(0, 'backend')

from app.services.job_fetcher import JobFetcher
from app.services.deduplicator import JobDeduplicator
from app.services.matcher import JobMatcher
from app.database.database import SessionLocal, init_db
from app.database.models import Preference, Job

async def test():
    # Initialize database
    init_db()

    # Create database session
    db = SessionLocal()

    try:
        # Get preferences
        pref = db.query(Preference).first()
        if not pref:
            print("ERROR: No preferences found")
            return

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
        print("Fetching jobs...")
        fetcher = JobFetcher()
        jobs = await fetcher.fetch_jobs(pref_dict)
        print(f"Fetched {len(jobs)} jobs")

        if not jobs:
            print("No jobs to save")
            return

        # Deduplicate
        print("Deduplicating...")
        deduplicator = JobDeduplicator()
        unique_jobs, num_duplicates = deduplicator.deduplicate(jobs)
        print(f"Unique jobs: {len(unique_jobs)}, Duplicates: {num_duplicates}")

        # Compute match scores
        print("Computing match scores...")
        matcher = JobMatcher()
        scored_jobs = matcher.compute_matches(unique_jobs, pref_dict)
        print(f"Scored {len(scored_jobs)} jobs")

        # Limit to jobs_per_day
        scored_jobs = scored_jobs[:pref.jobs_per_day]

        # Save to database
        print("Saving to database...")
        saved_count = 0
        for job_data in scored_jobs[:5]:  # Test with just 5 jobs
            try:
                # Check if job already exists (by URL)
                existing = db.query(Job).filter(Job.url == job_data["url"]).first()
                if existing:
                    print(f"Job already exists: {job_data['title']}")
                    continue

                # Create new job
                print(f"Creating job: {job_data['title']}")
                print(f"  Posted date type: {type(job_data.get('posted_date'))}")
                print(f"  Posted date value: {job_data.get('posted_date')}")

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
                db.commit()
                print(f"  [OK] Saved successfully")
                saved_count += 1

            except Exception as e:
                print(f"  [ERROR] Error saving job: {type(e).__name__}: {str(e)}")
                traceback.print_exc()
                db.rollback()
                break

        print(f"\nSUCCESS: Saved {saved_count} jobs")

    except Exception as e:
        print(f'ERROR: {type(e).__name__}: {str(e)}')
        traceback.print_exc()
    finally:
        db.close()

asyncio.run(test())
