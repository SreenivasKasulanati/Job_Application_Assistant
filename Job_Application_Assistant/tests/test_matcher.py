"""Test script to identify the exact location of the error"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

print("=" * 60)
print("Testing JobMatcher initialization...")
print("=" * 60)

try:
    print("\n1. Testing imports...")
    from backend.app.services.matcher import JobMatcher
    print("   [OK] Import successful")

    print("\n2. Creating JobMatcher instance...")
    matcher = JobMatcher()
    print("   [OK] JobMatcher created successfully")

    print("\n3. Testing with sample data...")
    jobs = [{
        "title": "Test Engineer",
        "company": "Test Company",
        "location": "Remote",
        "description": "Test description",
        "is_remote": True,
        "url": "http://test.com"
    }]

    preferences = {
        "job_titles": ["Engineer"],
        "locations": ["Remote"],
        "remote_preference": "Yes",
        "must_have_keywords": [],
        "nice_to_have_keywords": [],
        "exclude_keywords": [],
        "experience_level": ["Mid"],
        "requires_sponsorship": False,
        "h1b_transfer_ok": False,
        "salary_min": None,
        "salary_max": None
    }

    print("   Computing matches...")
    scored_jobs = matcher.compute_matches(jobs, preferences)
    print(f"   [OK] Successfully scored {len(scored_jobs)} jobs")
    print(f"   Match score: {scored_jobs[0]['match_score']:.2f}")

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)

except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    print("\nFull traceback:")
    traceback.print_exc()
    print("=" * 60)
