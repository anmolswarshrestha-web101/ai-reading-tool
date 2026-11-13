import os
import json

from dotenv import load_dotenv
from openai import OpenAI

from .summarizer import Summarizer


load_dotenv()


class OpenAISummarizer(Summarizer):

    def __init__(self):
        api_key = os.getenv("OPENROUTER_API_KEY")

        if not api_key:
            raise ValueError(
                "OPENROUTER_API_KEY was not found in the .env file."
            )

        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key
        )

        self.model = "nvidia/nemotron-3-super-120b-a12b:free"

    def summarize(self, text):

        prompt = f"""
You are an academic reading assistant.

Summarise the academic paper text below for an undergraduate student.

Your summary must contain:

1. Main topic
2. Research purpose
3. Key ideas
4. Methodology
5. Main findings or arguments
6. Important limitations

Rules:
- Use only information contained in the paper.
- Do not invent information.
- Keep the explanation clear and academically appropriate.
- If a section cannot be identified, say so instead of making it up.

Academic paper text:

{text}
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0
        )

        return response.choices[0].message.content

    def grade_quiz_answer(
        self,
        question,
        options,
        submitted_answer,
        paper_text
    ):

        prompt = f"""
You are a strict university academic quiz grader.

Your task is to determine whether the student's selected
multiple-choice answer is correct according ONLY to the
academic paper.

The academic paper is the primary source.

Do not use outside knowledge.
Do not guess.
Do not judge based on answer length.
Do not judge based only on wording.
Judge whether the meaning of the selected option is supported
by the academic paper.

ACADEMIC PAPER:
{paper_text}

QUESTION:
{question}

OPTIONS:
{options}

STUDENT'S SELECTED ANSWER:
{submitted_answer}

Return ONLY a JSON object.

The JSON object MUST have exactly these two fields:

"correct": true or false

"feedback": a short explanation based only on the paper.

Example:

{{
    "correct": true,
    "feedback": "The selected option is supported by the paper because..."
}}

Do not use Markdown.
Do not use code fences.
Do not write anything before or after the JSON object.
"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a strict academic quiz grader. "
                        "Return only valid JSON."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            response_format={
                "type": "json_object"
            }
        )

        result = response.choices[0].message.content

        if not result:
            raise ValueError(
                "The AI grader returned an empty response."
            )

        # Remove accidental Markdown fences if a model adds them.
        result = result.strip()

        if result.startswith("```"):
            result = result.replace("```json", "", 1)
            result = result.replace("```", "")
            result = result.strip()

        try:
            parsed = json.loads(result)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"AI grader returned invalid JSON: {result[:500]}"
            ) from error

        if "correct" not in parsed:
            raise ValueError(
                f"AI grader response is missing 'correct': {result[:500]}"
            )

        if not isinstance(parsed["correct"], bool):
            raise ValueError(
                f"AI grader returned an invalid 'correct' value: "
                f"{result[:500]}"
            )

        if "feedback" not in parsed:
            parsed["feedback"] = ""

        # Return normalized JSON for app.py.
        return json.dumps(parsed)