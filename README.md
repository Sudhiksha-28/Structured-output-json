# Structured Output: Reliable JSON from an AI Model

## Project overview
This beginner-friendly Python project asks an AI model to return candidate-profile data as JSON. The application checks the JSON before using it, rejects invalid output, and retries when necessary.

## Requirements
- Python 3.10 or newer
- pip
- An OpenAI API key only if you want to test a live model (optional)

## Project files
- `main.py` — schema/model definition, generation, validation, retry and output
- `requirements.txt` — Python dependencies
- `.env.example` — optional API configuration template
- `.gitignore` — excludes secrets and temporary files

## 1. Install
Open a terminal in this project folder and run:

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```bash
.venv\Scripts\activate
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

## 2. Run offline (no API key needed)
```bash
python main.py
```
The mock model intentionally returns an invalid response first. Pydantic rejects it because `experience_years` is text instead of an integer. The retry returns valid data.

## 3. Optional: use a live OpenAI model
1. Copy `.env.example` to `.env`.
2. Add your API key to `OPENAI_API_KEY` in `.env`.
3. Load the environment variables before running. One simple option is to add these two lines near the imports in `main.py`:

```python
from dotenv import load_dotenv
load_dotenv()
```

4. Run `python main.py`.

Keep `.env` private. Never upload your API key to GitHub.

## How the project works
1. **Schema:** `CandidateProfile` defines the required fields and types.
2. **Generation:** the model returns JSON. The offline mock makes the project testable without an API key.
3. **Validation:** `json.loads()` checks JSON syntax and Pydantic checks field names, types and constraints. Extra fields are forbidden.
4. **Retry/repair:** invalid output is rejected. The error is passed back to the model, and generation is retried up to three times.
5. **Typed result:** after validation, the program returns a `CandidateProfile` object and prints formatted JSON.

## Example successful output
```json
{
  "name": "Asha",
  "skills": ["Python", "SQL"],
  "experience_years": 0,
  "suitable_roles": ["Junior Data Analyst", "Python Intern"],
  "summary": "A beginner interested in data analysis and Python."
}
```

## GitHub submission
1. Create a **public** repository named `structured-output-json`.
2. Upload `main.py`, `requirements.txt`, `.env.example`, `.gitignore` and `README.md`.
3. Do not upload `.env` or any API key.
4. Open the public repository page and copy its URL.
5. Submit that repository URL on the UpStartInterns task page.

## What to write in your task explanation
"I created a Python script that generates structured JSON, validates it against a Pydantic schema, rejects invalid responses, and retries with validation feedback. The project also includes an offline mock mode so the validation and retry workflow can be tested without an API key."
