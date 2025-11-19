from typing import Dict, Any, Optional
import anthropic
from docx import Document
import os
from datetime import datetime
from ..config import settings
import logging

logger = logging.getLogger(__name__)


class ResumeCustomizer:
    """Customize resumes using Claude API and python-docx"""

    def __init__(self):
        """Initialize resume customizer"""
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.output_dir = settings.GENERATED_RESUMES_PATH

        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)

    def customize_resume(
        self,
        job: Dict[str, Any],
        master_resume_path: str,
        customization_level: str = "Medium"
    ) -> Optional[str]:
        """
        Customize resume for a specific job

        Args:
            job: Job dictionary with title, company, description, etc.
            master_resume_path: Path to master resume .docx file
            customization_level: "Light", "Medium", or "Heavy"

        Returns:
            Path to customized resume file, or None if failed
        """
        try:
            # Load master resume
            if not os.path.exists(master_resume_path):
                logger.error(f"Master resume not found: {master_resume_path}")
                return None

            doc = Document(master_resume_path)

            # Extract text from master resume
            resume_text = self._extract_text_from_docx(doc)

            # Extract key requirements from job
            key_requirements = self._extract_key_requirements(job)

            # Generate customized content using Claude
            customized_text = self._generate_customized_content(
                resume_text=resume_text,
                job=job,
                key_requirements=key_requirements,
                customization_level=customization_level
            )

            if not customized_text:
                logger.error("Failed to generate customized content")
                return None

            # Create new resume document with customized content
            output_path = self._create_customized_document(
                customized_text=customized_text,
                job=job
            )

            logger.info(f"Generated customized resume: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Error customizing resume: {e}")
            return None

    def _extract_text_from_docx(self, doc: Document) -> str:
        """Extract all text from a Word document"""
        full_text = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                full_text.append(paragraph.text)

        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        full_text.append(cell.text)

        return "\n".join(full_text)

    def _extract_key_requirements(self, job: Dict[str, Any]) -> str:
        """Extract key requirements from job description"""
        description = job.get("description", "")

        # Use Claude to extract key requirements
        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=500,
                messages=[
                    {
                        "role": "user",
                        "content": f"""Extract the key requirements and skills from this job description.
List the top 5-10 most important qualifications in a concise bullet-point format.

Job Title: {job.get('title', '')}
Company: {job.get('company', '')}

Job Description:
{description[:3000]}

Provide only the bullet points, no additional commentary."""
                    }
                ]
            )

            requirements = message.content[0].text
            return requirements

        except Exception as e:
            logger.error(f"Error extracting requirements: {e}")
            # Fallback: return first part of description
            return description[:500]

    def _generate_customized_content(
        self,
        resume_text: str,
        job: Dict[str, Any],
        key_requirements: str,
        customization_level: str
    ) -> Optional[str]:
        """Generate customized resume content using Claude API"""
        try:
            # Build customization instructions based on level
            if customization_level == "Light":
                instructions = """Make minimal changes to better align with the job requirements:
- Adjust the professional summary if present
- Reorder skills to prioritize relevant ones
- Maintain all existing content and structure"""

            elif customization_level == "Heavy":
                instructions = """Heavily customize the resume to match the job requirements:
- Rewrite the professional summary to align with the role
- Emphasize relevant experience and achievements
- Reorder and highlight applicable skills
- Adjust bullet points to showcase relevant accomplishments
- Maintain truthfulness - do not fabricate experience"""

            else:  # Medium (default)
                instructions = """Customize the resume to match the job requirements:
- Refine the professional summary to align with the role
- Emphasize relevant skills and experience
- Adjust bullet points to highlight applicable achievements
- Reorder sections to prioritize relevant content
- Maintain all factual information"""

            # Add sponsorship context if needed
            sponsorship_note = ""
            if job.get("requires_sponsorship"):
                sponsorship_note = "\n- Note: Candidate requires visa sponsorship. Highlight H1B transfer eligibility if applicable."

            # Create the prompt
            prompt = f"""You are a professional resume writer. Customize this resume for the following job opportunity.

Job Title: {job.get('title', '')}
Company: {job.get('company', '')}
Location: {job.get('location', '')}

Key Requirements:
{key_requirements}

Customization Level: {customization_level}
{instructions}{sponsorship_note}

Master Resume:
{resume_text}

IMPORTANT:
- Maintain the exact same formatting structure
- Keep all section headers identical
- Only modify the content to better match this specific role
- Do not fabricate any experience or skills
- Return ONLY the customized resume text, no additional commentary
- Preserve the professional tone and style

Return the complete customized resume:"""

            # Call Claude API
            message = self.client.messages.create(
                model="claude-sonnet-4-5-20250929",
                max_tokens=4000,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            customized_text = message.content[0].text

            # Log token usage for cost tracking
            input_tokens = message.usage.input_tokens
            output_tokens = message.usage.output_tokens
            logger.info(f"Claude API usage - Input: {input_tokens}, Output: {output_tokens}")

            return customized_text

        except Exception as e:
            logger.error(f"Error calling Claude API: {e}")
            return None

    def _create_customized_document(
        self,
        customized_text: str,
        job: Dict[str, Any]
    ) -> str:
        """Create a new Word document with customized content"""
        # Create new document
        doc = Document()

        # Add customized text to document
        # Split by paragraphs and add each one
        paragraphs = customized_text.split('\n')

        for para_text in paragraphs:
            if para_text.strip():
                # Check if it's a header (all caps or starts with specific keywords)
                if para_text.isupper() or any(
                    para_text.startswith(h) for h in [
                        'PROFESSIONAL', 'EXPERIENCE', 'EDUCATION', 'SKILLS',
                        'SUMMARY', 'OBJECTIVE', 'CERTIFICATIONS', 'PROJECTS'
                    ]
                ):
                    # Add as heading
                    doc.add_heading(para_text, level=1)
                else:
                    # Add as paragraph
                    doc.add_paragraph(para_text)

        # Generate filename
        company = job.get('company', 'Company').replace(' ', '_').replace('/', '_')
        title = job.get('title', 'Position').replace(' ', '_').replace('/', '_')
        date_str = datetime.now().strftime('%Y%m%d')

        filename = f"{company}_{title}_{date_str}.docx"
        filepath = os.path.join(self.output_dir, filename)

        # Save document
        doc.save(filepath)

        # Return absolute path to ensure it can be found from any working directory
        return os.path.abspath(filepath)

    def estimate_cost(self, num_resumes: int, customization_level: str = "Medium") -> Dict[str, Any]:
        """
        Estimate cost for generating resumes

        Args:
            num_resumes: Number of resumes to generate
            customization_level: Level of customization

        Returns:
            Dictionary with cost estimates
        """
        # Estimate tokens based on customization level
        if customization_level == "Light":
            avg_input_tokens = 1500
            avg_output_tokens = 800
        elif customization_level == "Heavy":
            avg_input_tokens = 2000
            avg_output_tokens = 1200
        else:  # Medium
            avg_input_tokens = 1800
            avg_output_tokens = 1000

        # Claude 3.5 Sonnet pricing (as of 2024)
        # $3 per million input tokens, $15 per million output tokens
        input_cost_per_million = 3.0
        output_cost_per_million = 15.0

        # Each resume needs 2 API calls: one for requirements extraction, one for customization
        total_input_tokens = (avg_input_tokens * 2) * num_resumes
        total_output_tokens = (avg_output_tokens * 2) * num_resumes

        input_cost = (total_input_tokens / 1_000_000) * input_cost_per_million
        output_cost = (total_output_tokens / 1_000_000) * output_cost_per_million
        total_cost = input_cost + output_cost

        return {
            "num_resumes": num_resumes,
            "total_input_tokens": total_input_tokens,
            "total_output_tokens": total_output_tokens,
            "input_cost": round(input_cost, 2),
            "output_cost": round(output_cost, 2),
            "total_cost": round(total_cost, 2)
        }
