from typing import List, Dict, Any, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)


class JobMatcher:
    """Match jobs to user preferences using semantic similarity and keyword matching"""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize matcher with sentence transformer model

        Args:
            model_name: Name of sentence transformer model to use
        """
        # Set cache directory to avoid Windows path issues
        # Use user's home directory with a simple path
        cache_dir = Path.home() / ".cache" / "sentence_transformers"
        cache_dir.mkdir(parents=True, exist_ok=True)
        os.environ['SENTENCE_TRANSFORMERS_HOME'] = str(cache_dir)

        logger.info(f"Loading sentence transformer model: {model_name}")
        logger.info(f"Cache directory: {cache_dir}")
        self.model = SentenceTransformer(model_name, cache_folder=str(cache_dir))
        self._user_profile_embedding = None
        self._user_preferences = None

    def compute_matches(
        self,
        jobs: List[Dict[str, Any]],
        preferences: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Compute match scores for all jobs

        Args:
            jobs: List of job dictionaries
            preferences: User preferences dictionary

        Returns:
            List of jobs with match_score and match_explanation added
        """
        if not jobs:
            return []

        # Store preferences for reuse
        self._user_preferences = preferences

        # Create user profile embedding
        user_profile = self._create_user_profile(preferences)
        self._user_profile_embedding = self.model.encode(user_profile, convert_to_tensor=False)

        # Compute score for each job
        scored_jobs = []
        for job in jobs:
            try:
                score, explanation = self._compute_job_score(job, preferences)
                job["match_score"] = score
                job["match_explanation"] = explanation
                scored_jobs.append(job)
            except Exception as e:
                logger.error(f"Error scoring job {job.get('title', 'Unknown')}: {e}")
                job["match_score"] = 0.0
                job["match_explanation"] = "Error computing match score"
                scored_jobs.append(job)

        # Sort by match score (descending)
        scored_jobs.sort(key=lambda x: x["match_score"], reverse=True)

        logger.info(f"Scored {len(scored_jobs)} jobs. Top score: {scored_jobs[0]['match_score']:.2f}")

        return scored_jobs

    def _compute_job_score(
        self,
        job: Dict[str, Any],
        preferences: Dict[str, Any]
    ) -> Tuple[float, str]:
        """
        Compute match score for a single job

        Returns:
            Tuple of (score, explanation)
        """
        explanation_parts = []
        total_score = 0.0

        # 1. SEMANTIC SIMILARITY (base score 0-1)
        job_text = self._create_job_text(job)
        job_embedding = self.model.encode(job_text, convert_to_tensor=False)

        # Compute cosine similarity
        semantic_score = self._cosine_similarity(self._user_profile_embedding, job_embedding)
        total_score += semantic_score
        explanation_parts.append(f"Semantic match: {semantic_score:.2f}")

        # 2. KEYWORD MATCHING
        keyword_score, keyword_explanation = self._score_keywords(job, preferences)
        total_score += keyword_score
        if keyword_explanation:
            explanation_parts.append(keyword_explanation)

        # 3. PREFERENCE MATCHING
        pref_score, pref_explanation = self._score_preferences(job, preferences)
        total_score += pref_score
        if pref_explanation:
            explanation_parts.extend(pref_explanation)

        # Normalize score to 0-1 range
        # Max possible score: 1.0 (semantic) + 0.6 (keywords) + 0.65 (preferences) = 2.25
        max_score = 2.25
        final_score = min(total_score / max_score, 1.0)

        explanation = " | ".join(explanation_parts)

        return final_score, explanation

    def _score_keywords(
        self,
        job: Dict[str, Any],
        preferences: Dict[str, Any]
    ) -> Tuple[float, str]:
        """Score job based on keyword matching"""
        score = 0.0
        explanations = []

        description = (job.get("description") or "").lower()
        title = (job.get("title") or "").lower()
        combined_text = f"{title} {description}"

        # Must-have keywords
        must_have = preferences.get("must_have_keywords", [])
        if must_have:
            matched_must_have = [kw for kw in must_have if kw.lower() in combined_text]
            if matched_must_have:
                score += 0.3
                explanations.append(f"Must-have skills: {', '.join(matched_must_have[:3])}")
            else:
                # Missing must-have keywords is a significant penalty
                score -= 0.2

        # Nice-to-have keywords
        nice_to_have = preferences.get("nice_to_have_keywords", [])
        if nice_to_have:
            matched_nice = [kw for kw in nice_to_have if kw.lower() in combined_text]
            if matched_nice:
                # +0.1 per keyword, max 0.3
                bonus = min(len(matched_nice) * 0.1, 0.3)
                score += bonus
                explanations.append(f"Bonus skills: {', '.join(matched_nice[:3])}")

        # Exclude keywords (filter out)
        exclude = preferences.get("exclude_keywords", [])
        if exclude:
            matched_exclude = [kw for kw in exclude if kw.lower() in combined_text]
            if matched_exclude:
                # This job should be filtered out
                score -= 1.0
                explanations.append(f"Contains excluded keywords: {', '.join(matched_exclude)}")

        explanation = " | ".join(explanations) if explanations else ""
        return score, explanation

    def _score_preferences(
        self,
        job: Dict[str, Any],
        preferences: Dict[str, Any]
    ) -> Tuple[float, List[str]]:
        """Score job based on preference matching"""
        score = 0.0
        explanations = []

        # Location match
        job_location = (job.get("location") or "").lower()
        pref_locations = [loc.lower() for loc in preferences.get("locations", [])]

        if pref_locations:
            if any(loc in job_location for loc in pref_locations):
                score += 0.2
                explanations.append("Location match")

        # Remote preference
        remote_pref = preferences.get("remote_preference", "No")
        is_remote = job.get("is_remote", False)

        if remote_pref == "Yes" and is_remote:
            score += 0.15
            explanations.append("Remote position")
        elif remote_pref == "No" and not is_remote:
            score += 0.1
            explanations.append("On-site position")
        elif remote_pref == "Hybrid":
            score += 0.05

        # Experience level match
        job_exp_level = job.get("experience_level", "")
        pref_exp_levels = preferences.get("experience_level", [])

        if pref_exp_levels and job_exp_level in pref_exp_levels:
            score += 0.1
            explanations.append(f"{job_exp_level} level match")

        # Sponsorship match (critical filter)
        requires_sponsorship = preferences.get("requires_sponsorship", False)
        h1b_transfer_ok = preferences.get("h1b_transfer_ok", False)

        if requires_sponsorship:
            description = (job.get("description") or "").lower()
            # Look for sponsorship keywords
            sponsorship_keywords = [
                "visa sponsorship", "h1b", "h-1b", "sponsor visa",
                "work authorization", "employment authorization"
            ]
            transfer_keywords = ["h1b transfer", "h-1b transfer", "transfer h1b"]

            has_sponsorship_mention = any(kw in description for kw in sponsorship_keywords)
            has_transfer_mention = any(kw in description for kw in transfer_keywords)

            if has_transfer_mention and h1b_transfer_ok:
                score += 0.15
                explanations.append("H1B transfer available")
            elif has_sponsorship_mention:
                score += 0.1
                explanations.append("Visa sponsorship mentioned")
            # Note: We don't penalize if sponsorship not mentioned,
            # as many jobs don't explicitly state this

        # Salary range match
        job_salary_min = job.get("salary_min")
        job_salary_max = job.get("salary_max")
        pref_salary_min = preferences.get("salary_min")
        pref_salary_max = preferences.get("salary_max")

        if pref_salary_min and job_salary_max:
            if job_salary_max >= pref_salary_min:
                score += 0.1
                explanations.append("Salary range match")

        return score, explanations

    def _create_user_profile(self, preferences: Dict[str, Any]) -> str:
        """Create a text representation of user profile for embedding"""
        parts = []

        # Job titles
        job_titles = preferences.get("job_titles", [])
        if job_titles:
            parts.append(f"Looking for: {', '.join(job_titles)}")

        # Skills
        must_have = preferences.get("must_have_keywords", [])
        if must_have:
            parts.append(f"Must-have skills: {', '.join(must_have)}")

        nice_to_have = preferences.get("nice_to_have_keywords", [])
        if nice_to_have:
            parts.append(f"Nice-to-have skills: {', '.join(nice_to_have)}")

        # Experience level
        exp_levels = preferences.get("experience_level", [])
        if exp_levels:
            parts.append(f"Experience level: {', '.join(exp_levels)}")

        # Industries
        industries = preferences.get("industries", [])
        if industries:
            parts.append(f"Industries: {', '.join(industries)}")

        # Remote preference
        remote_pref = preferences.get("remote_preference", "")
        if remote_pref:
            parts.append(f"Remote: {remote_pref}")

        return ". ".join(parts)

    def _create_job_text(self, job: Dict[str, Any]) -> str:
        """Create a text representation of job for embedding"""
        parts = []

        # Title and company
        title = job.get('title') or ''
        company = job.get('company') or ''
        parts.append(f"{title} at {company}")

        # Location
        location = job.get('location') or ''
        if location:
            parts.append(f"Location: {location}")

        # Remote status
        if job.get('is_remote', False):
            parts.append("Remote position")

        # Description (truncate to avoid token limits)
        description = (job.get('description') or '')[:1000]
        if description:
            parts.append(description)

        return ". ".join(parts)

    @staticmethod
    def _cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Compute cosine similarity between two vectors"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))
