# Tests Directory

This directory contains test files for the Job Application Assistant.

## Test Files

- **test_fetch.py**: Test job fetching from APIs
- **test_full_api.py**: Full API integration tests
- **test_full_fetch.py**: Complete job fetching workflow tests
- **test_matcher.py**: Test job matching algorithm

## Running Tests

From the project root:

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python tests/test_fetch.py
```

## Note

These tests may require:
- API keys configured in `.env`
- Backend services running
- Database initialized
