from .summarizer import Summarizer


class LocalSummarizer(Summarizer):

    def summarize(self, text):

        words = text.split()

        preview = " ".join(words[:100])

        return f"""
LOCAL TEST SUMMARY

Main topic:
Academic research and AI-assisted academic reading.

Key content:
{preview}

Note:
This is a local development summary used to test
the application's summarisation workflow without
calling an external AI API.
"""