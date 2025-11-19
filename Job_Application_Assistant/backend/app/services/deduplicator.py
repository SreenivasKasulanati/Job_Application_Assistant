from typing import List, Dict, Any, Tuple
from difflib import SequenceMatcher
import logging

logger = logging.getLogger(__name__)


class JobDeduplicator:
    """Remove duplicate jobs from fetched results"""

    def __init__(self, similarity_threshold: float = 0.85):
        """
        Initialize deduplicator

        Args:
            similarity_threshold: Threshold for fuzzy matching (0-1)
        """
        self.similarity_threshold = similarity_threshold

    def deduplicate(self, jobs: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], int]:
        """
        Remove duplicate jobs from list

        Args:
            jobs: List of job dictionaries

        Returns:
            Tuple of (unique_jobs, num_duplicates)
        """
        if not jobs:
            return [], 0

        unique_jobs = []
        duplicates_count = 0
        seen_signatures = set()

        for job in jobs:
            # Create a signature for exact matching
            signature = self._create_signature(job)

            # Check for exact duplicates
            if signature in seen_signatures:
                duplicates_count += 1
                logger.debug(f"Exact duplicate found: {job['title']} at {job['company']}")
                continue

            # Check for fuzzy duplicates
            is_duplicate = False
            for unique_job in unique_jobs:
                if self._is_fuzzy_duplicate(job, unique_job):
                    duplicates_count += 1
                    logger.debug(f"Fuzzy duplicate found: {job['title']} at {job['company']}")

                    # Keep the job from the more reliable source
                    if self._get_source_priority(job['source']) > self._get_source_priority(unique_job['source']):
                        # Replace the existing job with this one
                        unique_jobs.remove(unique_job)
                        unique_jobs.append(job)
                        seen_signatures.add(signature)

                    is_duplicate = True
                    break

            if not is_duplicate:
                unique_jobs.append(job)
                seen_signatures.add(signature)

        logger.info(f"Deduplicated {len(jobs)} jobs: {len(unique_jobs)} unique, {duplicates_count} duplicates")
        return unique_jobs, duplicates_count

    def _create_signature(self, job: Dict[str, Any]) -> str:
        """Create a unique signature for exact matching"""
        # Normalize strings for comparison
        title = (job.get("title") or "").lower().strip()
        company = (job.get("company") or "").lower().strip()
        location = (job.get("location") or "").lower().strip()

        return f"{title}|{company}|{location}"

    def _is_fuzzy_duplicate(self, job1: Dict[str, Any], job2: Dict[str, Any]) -> bool:
        """
        Check if two jobs are fuzzy duplicates

        Args:
            job1: First job dictionary
            job2: Second job dictionary

        Returns:
            True if jobs are likely duplicates
        """
        # Must be from same company
        if not self._are_similar_strings(
            job1.get("company", ""),
            job2.get("company", ""),
            threshold=0.9
        ):
            return False

        # Check title similarity
        title_similarity = self._string_similarity(
            job1.get("title", ""),
            job2.get("title", "")
        )

        if title_similarity >= self.similarity_threshold:
            # Check location similarity (if both have locations)
            location1 = job1.get("location", "")
            location2 = job2.get("location", "")

            if location1 and location2:
                location_similarity = self._string_similarity(location1, location2)
                # If titles are very similar and locations match, it's a duplicate
                if location_similarity >= 0.7:
                    return True
            else:
                # If we don't have location info but titles are very similar, consider duplicate
                return True

        # Check URL similarity (some jobs may have same URL)
        url1 = job1.get("url", "")
        url2 = job2.get("url", "")
        if url1 and url2 and url1 == url2:
            return True

        return False

    def _are_similar_strings(self, str1: str, str2: str, threshold: float = 0.85) -> bool:
        """Check if two strings are similar"""
        return self._string_similarity(str1, str2) >= threshold

    def _string_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate similarity between two strings

        Args:
            str1: First string
            str2: Second string

        Returns:
            Similarity score (0-1)
        """
        # Handle None values
        str1 = str1 or ""
        str2 = str2 or ""

        if not str1 or not str2:
            return 0.0

        # Normalize strings
        str1 = str1.lower().strip()
        str2 = str2.lower().strip()

        if str1 == str2:
            return 1.0

        return SequenceMatcher(None, str1, str2).ratio()

    def _get_source_priority(self, source: str) -> int:
        """
        Get priority of job source (higher is better)

        Args:
            source: Source name

        Returns:
            Priority value
        """
        priorities = {
            "JSearch": 2,
            "Adzuna": 1
        }
        return priorities.get(source, 0)
