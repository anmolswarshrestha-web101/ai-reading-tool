from services.local_summarizer import LocalSummarizer


test_text = """
Artificial intelligence is increasingly being used in education.
This paper examines how AI-assisted tools can support students
when reading academic material. The study discusses automated
summarisation, guided reading and knowledge retention.
"""


summarizer = LocalSummarizer()

summary = summarizer.summarize(test_text)

print("\n--- LOCAL SUMMARY TEST ---\n")
print(summary)