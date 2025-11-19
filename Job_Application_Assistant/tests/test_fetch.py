import asyncio
import sys
import traceback
sys.path.insert(0, 'backend')

from app.services.job_fetcher import JobFetcher

async def test():
    fetcher = JobFetcher()
    prefs = {
        'job_titles': ['Data Scientist'],
        'locations': ['Remote'],
        'posted_within_days': 7,
        'remote_preference': 'No'
    }
    try:
        jobs = await fetcher.fetch_jobs(prefs)
        print(f'SUCCESS: {len(jobs)} jobs fetched')
    except Exception as e:
        print(f'ERROR: {type(e).__name__}: {str(e)}')
        traceback.print_exc()

asyncio.run(test())
