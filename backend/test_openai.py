from services.openai_summarizer import OpenAISummarizer


test_text = """
Artificial intelligence is increasingly being used in education.
This paper examines how AI-assisted tools can support students
when reading academic material. The study discusses automated
summarisation, guided reading and knowledge retention.
"""


summarizer = OpenAISummarizer()

summary = summarizer.summarize(test_text)

print("\n--- AI SUMMARY ---\n")
print(summary)