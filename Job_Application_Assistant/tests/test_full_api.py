"""Test the full API flow to identify the exact error location"""
import sys
import os
import asyncio
import traceback

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

print("=" * 60)
print("Testing Full API Flow")
print("=" * 60)

async def test_api_flow():
    try:
        print("\n1. Setting up environment variables...")
        from pathlib import Path
        cache_dir = Path.home() / ".cache" / "sentence_transformers"
        cache_dir.mkdir(parents=True, exist_ok=True)
        os.environ['SENTENCE_TRANSFORMERS_HOME'] = str(cache_dir)
        os.environ['TRANSFORMERS_CACHE'] = str(cache_dir.parent / "transformers")
        os.environ['HF_HOME'] = str(cache_dir.parent / "huggingface")
        print("   [OK] Environment configured")

        print("\n2. Loading database...")
        from backend.app.database import get_db, Preference
        db = next(get_db())
        print("   [OK] Database loaded")

        print("\n3. Getting preferences...")
        pref = db.query(Preference).first()
        if not pref:
            print("   [ERROR] No preferences found")
            return
        print(f"   [OK] Preferences loaded: {len(pref.job_titles)} job titles")

        print("\n4. Creating preference dict...")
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
        print("   [OK] Preference dict created")

        print("\n5. Creating JobFetcher...")
        from backend.app.services import JobFetcher
        fetcher = JobFetcher()
        print("   [OK] JobFetcher created")

        print("\n6. Fetching jobs from APIs...")
        jobs = await fetcher.fetch_jobs(pref_dict)
        print(f"   [OK] Fetched {len(jobs)} jobs")

        if not jobs:
            print("\n   [WARNING] No jobs found, creating sample job for testing...")
            jobs = [{
                "title": "Sample Data Scientist",
                "company": "Sample Company",
                "location": "Remote",
                "description": "Sample job description",
                "source": "Test",
                "posted_date": None,
                "salary_min": 100000,
                "salary_max": 150000,
                "requires_sponsorship": None,
                "is_remote": True,
                "job_type": "Full-time",
                "experience_level": "Mid",
                "url": "http://example.com"
            }]

        print("\n7. Creating JobDeduplicator...")
        from backend.app.services import JobDeduplicator
        deduplicator = JobDeduplicator()
        print("   [OK] JobDeduplicator created")

        print("\n8. Deduplicating jobs...")
        unique_jobs, num_duplicates = deduplicator.deduplicate(jobs)
        print(f"   [OK] Deduplicated: {len(unique_jobs)} unique, {num_duplicates} duplicates")

        print("\n9. Creating JobMatcher...")
        from backend.app.services import JobMatcher
        matcher = JobMatcher()
        print("   [OK] JobMatcher created")

        print("\n10. Computing match scores...")
        scored_jobs = matcher.compute_matches(unique_jobs, pref_dict)
        print(f"   [OK] Scored {len(scored_jobs)} jobs")
        if scored_jobs:
            print(f"   Top match score: {scored_jobs[0]['match_score']:.2f}")

        print("\n" + "=" * 60)
        print("ALL STEPS COMPLETED SUCCESSFULLY!")
        print("=" * 60)

    except Exception as e:
        print(f"\n[ERROR] {e}")
        print("\nFull traceback:")
        traceback.print_exc()
        print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_api_flow())
