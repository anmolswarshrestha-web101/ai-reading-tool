import os

from dotenv import load_dotenv
from openai import OpenAI

from .summarizer import Summarizer


load_dotenv()


class OpenAISummarizer(Summarizer):

    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")

        if not api_key:
            raise ValueError(
                "OPENAI_API_KEY was not found in the .env file."
            )

        self.client = OpenAI(api_key=api_key)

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

Do not invent information that is not present in the paper.

Academic paper text:

{text}
"""

        response = self.client.responses.create(
            model="gpt-5.6-luna",
            input=prompt
        )

        return response.output_text