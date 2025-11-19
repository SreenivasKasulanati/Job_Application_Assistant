# Job Application Assistant

A complete job application management system with intelligent matching and AI-powered resume customization.

## Features

### 🔍 Smart Job Search
- Fetch jobs from multiple sources (JSearch via RapidAPI, Adzuna)
- Automatic deduplication of job postings
- Configure up to 50 jobs per day
- Filter by location, remote status, salary, experience level, and more

### 🎯 Intelligent Matching
- **Semantic Matching**: Uses sentence-transformers (all-MiniLM-L6-v2) to understand job descriptions
- **Keyword Matching**: Must-have, nice-to-have, and exclude keywords
- **Preference Matching**: Location, remote status, sponsorship requirements, salary range
- Match scores from 0-100% with detailed explanations

### 📄 AI-Powered Resume Customization
- Automatically customize resumes using Claude 3.5 Sonnet
- Three customization levels: Light, Medium, Heavy
- Generate customized resumes for top 15 matches (configurable)
- Download resumes in .docx format

### 📊 Application Tracking
- Track application status (Pending, Applied, Interview, Offer, Rejected, Declined)
- Add notes and interview dates
- Application funnel visualization
- Export applications to CSV

### 📈 Analytics Dashboard
- Key metrics and statistics
- Application funnel analysis
- Top companies and locations
- Source distribution
- Conversion rate tracking
- Personalized insights and recommendations

## Architecture

- **Backend**: FastAPI with async support
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: Streamlit with multi-page layout
- **Job APIs**: JSearch (RapidAPI) + Adzuna API
- **Matching**: sentence-transformers for semantic matching
- **Resume Generation**: python-docx + Anthropic Claude API

## Prerequisites

- Python 3.9 or higher
- API Keys (see below)

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Job_Application_Assistant
```

### 2. Set Up Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

#### Backend

```bash
cd backend
pip install -r requirements.txt
cd ..
```

#### Frontend

```bash
cd frontend
pip install -r requirements.txt
cd ..
```

### 4. Configure API Keys

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit the `.env` file and add your API keys:

```env
# API Keys
RAPIDAPI_KEY=your_rapidapi_key_here
ADZUNA_APP_ID=your_adzuna_app_id_here
ADZUNA_API_KEY=your_adzuna_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Database
DATABASE_URL=sqlite:///./data/application.db

# Backend
BACKEND_HOST=localhost
BACKEND_PORT=8000

# Settings
MAX_JOBS_PER_FETCH=100
DEFAULT_JOBS_PER_DAY=50
DEFAULT_RESUMES_TO_GENERATE=15
```

## Getting API Keys

### RapidAPI (for JSearch)

1. Go to [RapidAPI JSearch](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch)
2. Sign up for a free account
3. Subscribe to the JSearch API (free tier available)
4. Copy your API key from the dashboard
5. Add it to `.env` as `RAPIDAPI_KEY`

**Free Tier**: 250 requests/month

### Adzuna API

1. Go to [Adzuna Developer Portal](https://developer.adzuna.com/signup)
2. Sign up for a developer account
3. Create an application
4. Copy your App ID and API Key
5. Add them to `.env` as `ADZUNA_APP_ID` and `ADZUNA_API_KEY`

**Free Tier**: 250 requests/month

### Anthropic (for Claude API)

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up for an account
3. Add credits to your account (pay-as-you-go)
4. Generate an API key
5. Add it to `.env` as `ANTHROPIC_API_KEY`

**Pricing**:
- Claude 3.5 Sonnet: $3 per million input tokens, $15 per million output tokens
- Estimated cost: ~$0.10-0.20 per customized resume

## Running the Application

### Quick Start (Recommended)

**Windows Users**: Simply double-click `start_app.bat` in the project root, or run:

```bash
start_app.bat
```

This will automatically:
- Start the Backend server on `http://localhost:8000`
- Start the Frontend server on `http://localhost:8501`
- Open both in separate terminal windows
- The frontend will open automatically in your browser

**To stop both servers**: Double-click `stop_app.bat` or close both terminal windows (or press `CTRL+C` in each).

### Manual Start (Alternative)

If you prefer to start services individually:

**Backend:**
```bash
# Windows
start_backend.bat

# Or manually:
cd backend
uvicorn app.main:app --reload
```

**Frontend:** (in a new terminal)
```bash
# Windows
start_frontend.bat

# Or manually:
cd frontend
streamlit run streamlit_app.py
```

## Usage Guide

### 1. Configure Preferences (⚙️ Preferences Page)

Set up your job search criteria:

- **Role & Location**: Job titles, locations, remote preference, visa sponsorship
- **Job Details**: Experience level, job type, salary range, posting date
- **Keywords**: Must-have skills, nice-to-have skills, keywords to exclude
- **Company Preferences**: Company size, industries, target/exclude companies
- **Search Settings**: Jobs per day, number of resumes to generate, customization level
- **Master Resume**: Upload your master resume (.docx format)

### 2. Fetch Jobs (🔍 Job Search Page)

- Review your current preferences
- Click "Fetch New Jobs"
- Wait for jobs to be fetched from JSearch and Adzuna
- View results summary (total fetched, unique jobs, duplicates removed)

### 3. Review Matches (📊 Job Matches Page)

- View all jobs sorted by match score
- Filter by:
  - Minimum match score
  - Source (JSearch/Adzuna)
  - Remote status
  - Company name
- Expand each job to see:
  - Full description
  - Match explanation
  - Salary, location, job type, experience level
- Actions:
  - Open job URL
  - Generate customized resume
  - Mark as applied
  - Mark as not interested

### 4. Generate Resumes (📄 Resume Generator Page)

**Quick Generation:**
- Select number of top matches
- Preview selected jobs
- Click "Generate Top N Resumes"
- View estimated cost
- Confirm generation

**Custom Selection:**
- Select specific jobs manually
- Generate resumes individually or in batch

**View Generated Resumes:**
- Download resumes in .docx format
- View which jobs have resumes
- Access job posting links

### 5. Track Applications (📈 Application Tracker Page)

- View all applications
- Filter by status
- Update application status:
  - Pending → Applied → Interview → Offer
  - Or mark as Rejected/Declined
- Add notes and interview dates
- Export applications to CSV
- View application funnel

### 6. View Analytics (📊 Dashboard Page)

- Key metrics: Total jobs, applications, interviews, offers
- Application status breakdown (pie chart)
- Job source distribution
- Top companies and locations
- Application funnel with conversion rates
- Recent activity
- Personalized insights and recommendations

## Project Structure

```
Job_Application_Assistant/
├── backend/                             # Backend API
│   ├── app/
│   │   ├── main.py                      # FastAPI entry point
│   │   ├── config.py                    # Configuration & API keys
│   │   ├── database/
│   │   │   ├── models.py                # SQLAlchemy models
│   │   │   └── database.py              # DB connection
│   │   ├── services/
│   │   │   ├── job_fetcher.py           # JSearch + Adzuna integration
│   │   │   ├── matcher.py               # Semantic matching engine
│   │   │   ├── resume_customizer.py     # Claude API for resumes
│   │   │   └── deduplicator.py          # Duplicate removal
│   │   └── api/
│   │       └── routes.py                # API endpoints
│   └── requirements.txt
├── frontend/                            # Streamlit UI
│   ├── streamlit_app.py                 # Main entry point
│   ├── pages/
│   │   ├── 1_⚙️_Preferences.py          # Preference settings
│   │   ├── 2_🔍_Job_Search.py           # Fetch jobs
│   │   ├── 3_📊_Job_Matches.py          # View ranked jobs
│   │   ├── 4_📄_Resume_Generator.py     # Generate resumes
│   │   ├── 5_📈_Application_Tracker.py  # Track applications
│   │   └── 6_📊_Dashboard.py            # Analytics dashboard
│   ├── components/
│   │   └── job_card.py                  # Reusable job display
│   └── requirements.txt
├── data/                                # Application data
│   ├── generated_resumes/               # Output folder for resumes
│   ├── master_resume.docx               # Your template resume
│   └── application.db                   # SQLite database
├── scripts/                             # Utility scripts
│   ├── check_db.py                      # Database inspection
│   ├── query_db.py                      # Database queries
│   └── fixes/                           # One-time migration scripts
├── tests/                               # Test files
│   ├── test_fetch.py                    # Job fetching tests
│   ├── test_full_api.py                 # API integration tests
│   ├── test_full_fetch.py               # Complete workflow tests
│   └── test_matcher.py                  # Matching algorithm tests
├── logs/                                # Application logs
│   └── app.log
├── venv_fresh/                          # Virtual environment
├── .env                                 # API keys (DO NOT COMMIT)
├── .env.example                         # Template for .env
├── .gitignore
├── start_app.bat                        # Windows: Start both servers (recommended)
├── stop_app.bat                         # Windows: Stop both servers
├── start_backend.bat                    # Windows: Start backend only
├── start_frontend.bat                   # Windows: Start frontend only
└── README.md
```

## Database Schema

### preferences
- User job search preferences
- One row per user (singleton)

### jobs
- All fetched jobs
- Includes match scores and explanations
- Tracks duplicates

### applications
- Application tracking
- Links to jobs table
- Status, notes, dates, resume paths

## API Endpoints

### Preferences
- `POST /api/preferences` - Create/update preferences
- `GET /api/preferences` - Get current preferences

### Jobs
- `POST /api/fetch-jobs` - Fetch new jobs
- `GET /api/jobs` - Get all jobs (with filters)
- `GET /api/jobs/{id}` - Get specific job

### Resumes
- `POST /api/jobs/{id}/generate-resume` - Generate single resume
- `POST /api/jobs/generate-resumes` - Batch generate resumes

### Applications
- `POST /api/applications` - Create application
- `GET /api/applications` - Get all applications
- `PUT /api/applications/{id}` - Update application

### Statistics
- `GET /api/stats` - Get dashboard statistics

## Troubleshooting

### Backend not connecting

1. Make sure the backend server is running:
   ```bash
   cd backend
   python -m app.main
   ```

2. Check if port 8000 is available

3. Verify API keys in `.env` file

### No jobs found

1. Check API keys are valid
2. Verify preferences are saved
3. Try broader search criteria
4. Check API rate limits

### Resume generation failing

1. Ensure master resume is uploaded
2. Check Anthropic API key is valid
3. Verify you have credits in your Anthropic account
4. Check logs for specific errors

### Database errors

1. Delete `data/application.db` to reset
2. Restart the backend server
3. Database will be recreated automatically

## Cost Estimates

### Job Fetching (Free Tiers)
- JSearch: 250 requests/month (free)
- Adzuna: 250 requests/month (free)
- Recommended: Fetch jobs 2-3 times per week

### Resume Generation (Claude API)
- Approximately $0.10-0.20 per resume
- For 15 resumes: ~$1.50-3.00
- For 30 resumes: ~$3.00-6.00

**Monthly Estimate** (typical usage):
- 10 job searches per month: Free
- 50 resumes generated: $5-10
- **Total: $5-10/month**

## Best Practices

### Job Search Strategy
1. Set specific job titles and keywords
2. Fetch jobs 2-3 times per week
3. Review and apply to top 10-20 matches
4. Customize resumes for high-match jobs
5. Track all applications immediately

### Resume Customization
1. Keep your master resume up-to-date
2. Use "Medium" customization for most jobs
3. Use "Heavy" for highly desired positions
4. Review AI-generated resumes before sending
5. Make manual adjustments if needed

### Application Tracking
1. Update status immediately after each step
2. Add detailed notes about interviews
3. Set reminders for follow-ups
4. Track which approaches work best
5. Analyze your conversion rates

## Security

- Never commit the `.env` file
- Keep API keys secure
- Regularly rotate API keys
- Use environment variables for all secrets
- Review generated resumes for accuracy

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
1. Check the Troubleshooting section
2. Review the logs in `logs/app.log`
3. Open an issue on GitHub
4. Consult API documentation:
   - [JSearch API Docs](https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch)
   - [Adzuna API Docs](https://developer.adzuna.com/docs/search)
   - [Anthropic API Docs](https://docs.anthropic.com/)

## Roadmap

Future enhancements:
- [ ] Cover letter generation
- [ ] Email templates for follow-ups
- [ ] Integration with LinkedIn
- [ ] Job alerts and notifications
- [ ] Interview preparation assistance
- [ ] Salary negotiation insights
- [ ] Network tracking
- [ ] Multiple resume templates
- [ ] A/B testing for resumes
- [ ] Mobile app

## Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/)
- [Streamlit](https://streamlit.io/)
- [Anthropic Claude](https://www.anthropic.com/)
- [Sentence Transformers](https://www.sbert.net/)
- [SQLAlchemy](https://www.sqlalchemy.org/)

---

**Happy Job Hunting! 🎯**
