"""
Structured Output Demo
- Requests structured JSON from an OpenAI model when OPENAI_API_KEY is set.
- Uses a mock model when no API key is configured, so the project runs for free.
- Validates every response with Pydantic and retries/repairs invalid output.
"""
import json
import os
from typing import List

from pydantic import BaseModel, ConfigDict, Field, ValidationError

MAX_ATTEMPTS = 3


class CandidateProfile(BaseModel):
    """The exact data structure our application accepts."""
    model_config = ConfigDict(extra="forbid", strict=True)

    name: str = Field(min_length=1)
    skills: List[str] = Field(min_length=1)
    experience_years: int = Field(ge=0, le=50)
    suitable_roles: List[str] = Field(min_length=1)
    summary: str = Field(min_length=10)


class MockModel:
    """Offline demonstration: first response is invalid, second is valid."""
    def __init__(self):
        self.calls = 0

    def generate(self, prompt: str, repair_message: str = "") -> str:
        self.calls += 1
        if self.calls == 1:
            # Deliberately invalid: experience_years is text, not an integer.
            return json.dumps({
                "name": "Asha",
                "skills": ["Python", "SQL"],
                "experience_years": "two",
                "suitable_roles": ["Junior Data Analyst"],
                "summary": "A beginner interested in data analysis."
            })
        return json.dumps({
            "name": "Asha",
            "skills": ["Python", "SQL"],
            "experience_years": 0,
            "suitable_roles": ["Junior Data Analyst", "Python Intern"],
            "summary": "A beginner interested in data analysis and Python."
        })


class OpenAIModel:
    """Optional live model. Requires OPENAI_API_KEY and the openai package."""
    def __init__(self):
        from openai import OpenAI
        self.client = OpenAI()
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def generate(self, prompt: str, repair_message: str = "") -> str:
        schema = CandidateProfile.model_json_schema()
        instruction = (
            "Extract a candidate profile from the user's text. "
            "Return only data matching the supplied JSON schema. "
            "Do not invent experience."
        )
        if repair_message:
            instruction += (
                "\nYour previous output failed validation. Fix it. "
                "Validation error: " + repair_message
            )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": instruction},
                {"role": "user", "content": prompt},
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "candidate_profile",
                    "strict": True,
                    "schema": schema,
                },
            },
        )
        return response.choices[0].message.content or ""


def get_model():
    if os.getenv("OPENAI_API_KEY"):
        return OpenAIModel()
    return MockModel()


def get_valid_profile(model, prompt: str) -> CandidateProfile:
    """Try generation, parse JSON, validate it, and retry after failures."""
    repair_message = ""
    last_error = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        raw_output = model.generate(prompt, repair_message)

        try:
            # Reject malformed JSON before schema validation.
            parsed_json = json.loads(raw_output)
            profile = CandidateProfile.model_validate(parsed_json)
            print(f"Valid output received on attempt {attempt}.")
            return profile
        except (json.JSONDecodeError, ValidationError) as exc:
            last_error = str(exc)
            print(f"Attempt {attempt} failed validation.")
            repair_message = last_error

    raise RuntimeError(
        f"Could not get valid structured output after {MAX_ATTEMPTS} attempts. "
        f"Last error: {last_error}"
    )


def main():
    prompt = (
        "Candidate name: Asha. Skills: Python and SQL. "
        "Experience: beginner with no professional experience. "
        "Interested in data analysis internships."
    )

    model = get_model()
    profile = get_valid_profile(model, prompt)

    print("\nValidated JSON:")
    print(profile.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
