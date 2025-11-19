import httpx
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from ..config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class JobFetcher:
    """Fetch jobs from multiple APIs"""

    def __init__(self):
        self.rapidapi_key = settings.RAPIDAPI_KEY
        self.adzuna_app_id = settings.ADZUNA_APP_ID
        self.adzuna_api_key = settings.ADZUNA_API_KEY

    async def fetch_jobs(self, preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Fetch jobs from all sources concurrently

        Args:
            preferences: User preferences dictionary

        Returns:
            List of unified job dictionaries
        """
        tasks = []

        if self.rapidapi_key:
            tasks.append(self.fetch_from_jsearch(preferences))
        else:
            logger.warning("RapidAPI key not set, skipping JSearch")

        if self.adzuna_app_id and self.adzuna_api_key:
            tasks.append(self.fetch_from_adzuna(preferences))
        else:
            logger.warning("Adzuna credentials not set, skipping Adzuna")

        if not tasks:
            logger.error("No API credentials configured")
            return []

        # Fetch from all sources concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Combine results
        all_jobs = []
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Error fetching jobs: {result}")
            elif isinstance(result, list):
                all_jobs.extend(result)

        return all_jobs

    async def fetch_from_jsearch(self, preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Fetch jobs from JSearch API (RapidAPI)

        API Documentation: https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
        """
        jobs = []

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Build query from preferences
                job_titles = preferences.get("job_titles", [])
                if not job_titles:
                    logger.warning("No job titles specified in preferences")
                    return []

                # Process each job title
                for job_title in job_titles[:3]:  # Limit to first 3 titles to avoid rate limits
                    # Build search query
                    query = job_title

                    # Add location to query
                    locations = preferences.get("locations", [])
                    if locations and locations[0] != "Remote":
                        query += f" in {locations[0]}"

                    url = "https://jsearch.p.rapidapi.com/search"

                    headers = {
                        "X-RapidAPI-Key": self.rapidapi_key,
                        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
                    }

                    params = {
                        "query": query,
                        "page": "1",
                        "num_pages": "1",
                        "date_posted": self._get_date_posted_filter(preferences.get("posted_within_days", 7))
                    }

                    # Add remote filter if needed
                    if preferences.get("remote_preference") == "Yes":
                        params["remote_jobs_only"] = "true"

                    logger.info(f"Fetching from JSearch: {query}")

                    response = await client.get(url, headers=headers, params=params)
                    response.raise_for_status()

                    data = response.json()

                    # Parse response
                    if "data" in data:
                        for job_data in data["data"]:
                            job = self._parse_jsearch_job(job_data)
                            if job:
                                jobs.append(job)

                    # Small delay to avoid rate limiting
                    await asyncio.sleep(0.5)

            logger.info(f"Fetched {len(jobs)} jobs from JSearch")

        except Exception as e:
            logger.error(f"Error fetching from JSearch: {e}")
            raise

        return jobs

    async def fetch_from_adzuna(self, preferences: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Fetch jobs from Adzuna API

        API Documentation: https://developer.adzuna.com/docs/search
        """
        jobs = []

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                job_titles = preferences.get("job_titles", [])
                locations = preferences.get("locations", [])

                if not job_titles:
                    logger.warning("No job titles specified in preferences")
                    return []

                # Process each job title
                for job_title in job_titles[:3]:  # Limit to avoid rate limits
                    # Adzuna uses country codes (us, uk, etc.)
                    country = "us"  # Default to US, can be made configurable

                    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"

                    params = {
                        "app_id": self.adzuna_app_id,
                        "app_key": self.adzuna_api_key,
                        "what": job_title,
                        "results_per_page": 20,
                        "max_days_old": preferences.get("posted_within_days", 7)
                    }

                    # Add location if specified and not remote
                    if locations and locations[0] != "Remote":
                        params["where"] = locations[0]

                    # Add salary filter if specified
                    if preferences.get("salary_min"):
                        params["salary_min"] = preferences["salary_min"]
                    if preferences.get("salary_max"):
                        params["salary_max"] = preferences["salary_max"]

                    logger.info(f"Fetching from Adzuna: {job_title}")

                    response = await client.get(url, params=params)
                    response.raise_for_status()

                    data = response.json()

                    # Parse response
                    if "results" in data:
                        for job_data in data["results"]:
                            job = self._parse_adzuna_job(job_data)
                            if job:
                                jobs.append(job)

                    # Small delay to avoid rate limiting
                    await asyncio.sleep(0.5)

            logger.info(f"Fetched {len(jobs)} jobs from Adzuna")

        except Exception as e:
            logger.error(f"Error fetching from Adzuna: {e}")
            raise

        return jobs

    def _parse_jsearch_job(self, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse JSearch API response into unified format"""
        try:
            # Extract posted date
            posted_date = None
            if "job_posted_at_datetime_utc" in data:
                try:
                    posted_date = datetime.fromisoformat(
                        data["job_posted_at_datetime_utc"].replace("Z", "+00:00")
                    )
                except:
                    pass

            # Determine if remote
            is_remote = False
            if data.get("job_is_remote", False):
                is_remote = True
            else:
                job_title = data.get("job_title") or ""
                job_desc = data.get("job_description") or ""
                if "remote" in job_title.lower():
                    is_remote = True
                elif "remote" in job_desc.lower():
                    is_remote = True

            # Extract and convert salary to int
            salary_min = None
            salary_max = None
            if data.get("job_min_salary") is not None:
                salary_min = int(data["job_min_salary"])
            if data.get("job_max_salary") is not None:
                salary_max = int(data["job_max_salary"])

            return {
                "title": data.get("job_title", "Unknown Title"),
                "company": data.get("employer_name", "Unknown Company"),
                "location": data.get("job_city", "") + ", " + data.get("job_state", "")
                    if data.get("job_city") else data.get("job_country", "Unknown"),
                "url": data.get("job_apply_link") or data.get("job_google_link", ""),
                "description": data.get("job_description", ""),
                "source": "JSearch",
                "posted_date": posted_date,
                "salary_min": salary_min,
                "salary_max": salary_max,
                "is_remote": is_remote,
                "job_type": data.get("job_employment_type", "").replace("_", "-").title(),
                "experience_level": self._extract_experience_level(data.get("job_description", "")),
                "raw_data": data
            }
        except Exception as e:
            logger.error(f"Error parsing JSearch job: {e}")
            return None

    def _parse_adzuna_job(self, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Parse Adzuna API response into unified format"""
        try:
            # Extract posted date
            posted_date = None
            if "created" in data:
                try:
                    posted_date = datetime.fromisoformat(data["created"].replace("Z", "+00:00"))
                except:
                    pass

            # Extract location
            location = data.get("location", {}).get("display_name", "Unknown")

            # Determine if remote
            is_remote = False
            description = (data.get("description") or "").lower()
            title = (data.get("title") or "").lower()
            if "remote" in title or "remote" in description:
                is_remote = True

            # Extract salary
            salary_min = None
            salary_max = None
            if "salary_min" in data:
                salary_min = int(data["salary_min"])
            if "salary_max" in data:
                salary_max = int(data["salary_max"])

            return {
                "title": data.get("title", "Unknown Title"),
                "company": data.get("company", {}).get("display_name", "Unknown Company"),
                "location": location,
                "url": data.get("redirect_url", ""),
                "description": data.get("description", ""),
                "source": "Adzuna",
                "posted_date": posted_date,
                "salary_min": salary_min,
                "salary_max": salary_max,
                "is_remote": is_remote,
                "job_type": data.get("contract_type", "Full-time"),
                "experience_level": self._extract_experience_level(data.get("description", "")),
                "raw_data": data
            }
        except Exception as e:
            logger.error(f"Error parsing Adzuna job: {e}")
            return None

    def _get_date_posted_filter(self, days: int) -> str:
        """Convert days to JSearch date_posted filter"""
        if days <= 1:
            return "today"
        elif days <= 3:
            return "3days"
        elif days <= 7:
            return "week"
        elif days <= 14:
            return "week"
        else:
            return "month"

    def _extract_experience_level(self, description: str) -> str:
        """Extract experience level from job description"""
        # Handle None or empty description
        if not description:
            return "Mid"  # Default to Mid if no description

        description_lower = description.lower()

        if any(term in description_lower for term in ["senior", "sr.", "lead", "principal", "staff"]):
            return "Senior"
        elif any(term in description_lower for term in ["mid-level", "mid level", "intermediate"]):
            return "Mid"
        elif any(term in description_lower for term in ["entry", "junior", "graduate", "jr."]):
            return "Entry"

        return "Mid"  # Default to Mid if unclear
