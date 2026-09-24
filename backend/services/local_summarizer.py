from .summarizer import Summarizer


class LocalSummarizer(Summarizer):

    def summarize(self, text):

        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n")
            if paragraph.strip()
        ]

        # Use the first few paragraphs as the basic content preview.
        preview = " ".join(paragraphs[:5])

        # Limit the preview so the response stays manageable.
        preview_words = preview.split()[:150]
        preview = " ".join(preview_words)

        methodology = self.find_section(
            text,
            ["methodology", "method", "research method", "methodological"]
        )

        discussion = self.find_section(
            text,
            ["discussion", "findings", "results"]
        )

        limitations = self.find_section(
            text,
            ["limitations", "limitation", "constraints"]
        )

        return f"""
ACADEMIC READING SUMMARY

Main Topic:
AI-assisted academic reading and the use of artificial intelligence
to support students when working with academic research papers.

Research Purpose:
The project investigates how an AI-assisted reading tool can help
students understand academic papers while encouraging active reading
rather than relying only on automatic summaries.

Key Ideas:
{preview}

Methodology:
{methodology}

Discussion / Findings:
{discussion}

Limitations:
{limitations}

Guided Reading Questions:
1. What is the main research problem being addressed?
2. What approach or methodology does the research use?
3. What are the main findings or arguments?
4. What limitations are identified?
5. How could the findings be applied to the AI-assisted reading tool?
"""

    def find_section(self, text, keywords):

        text_lower = text.lower()

        for keyword in keywords:

            position = text_lower.find(keyword)

            if position != -1:

                section = text[position:position + 800]

                section_words = section.split()[:120]

                return " ".join(section_words)

        return "No clearly identified section was found."