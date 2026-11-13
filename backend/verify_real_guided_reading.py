
import sqlite3
from pathlib import Path
from section_detector import detect_sections, create_guided_reading

db_path = Path("reading_tool.db")

connection = sqlite3.connect(db_path)
connection.row_factory = sqlite3.Row

paper = connection.execute(
    "SELECT id, filename, extracted_text FROM papers WHERE id = ?",
    (88,)
).fetchone()

connection.close()

if paper is None:
    raise SystemExit("ERROR: Paper ID 88 was not found.")

print("PAPER:", paper["filename"])
print("EXTRACTED CHARACTERS:", len(paper["extracted_text"]))

sections = detect_sections(paper["extracted_text"])

print("\n========== SECTION DETECTION ==========")

for name in ("methodology", "discussion", "limitations"):
    section = sections.get(name)

    print(f"\n{name.upper()}")

    if not section or not section.get("found"):
        print("FOUND: False")
        continue

    print("FOUND: True")
    print("HEADING:", section.get("heading"))
    print("TEXT LENGTH:", len(section.get("text", "")))
    print("TEXT PREVIEW:", section.get("text", "")[:500])

guided = create_guided_reading(sections)

print("\n========== GENERATED QUESTIONS ==========")

for name in ("methodology", "discussion", "limitations"):
    result = guided[name]
    questions = result.get("questions", [])

    print(f"\n{name.upper()}")
    print("FOUND:", result.get("found"))
    print("QUESTION COUNT:", len(questions))

    for index, question in enumerate(questions, 1):
        print(f"\n{index}. {question}")

print("\n========== FINAL RESULT ==========")

all_detected = all(
    sections.get(name) and sections[name].get("found")
    for name in ("methodology", "discussion", "limitations")
)

all_four = all(
    len(guided[name].get("questions", [])) == 4
    for name in ("methodology", "discussion", "limitations")
)

print("ALL THREE SECTIONS DETECTED:", all_detected)
print("FOUR QUESTIONS PER SECTION:", all_four)

if all_detected and all_four:
    print("PASS: REAL PDF GUIDED READING TEST")
else:
    print("FAIL: FURTHER REPAIR REQUIRED")
