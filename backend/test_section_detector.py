from section_detector import detect_sections, create_guided_reading


sample_paper = """
1. Introduction

Artificial intelligence is increasingly used in academic reading.

2. Literature Review

Previous studies have examined AI-assisted learning.

3. Methodology

This study used a controlled experimental design.
Twenty-four undergraduate students participated.
Data was collected using reading tasks and quizzes.

4. Results

The results showed differences in reading time.

5. Discussion

The findings suggest that guided reading may improve
student engagement with important parts of research papers.

6. Limitations

The study used a relatively small sample.
The experiment was conducted within one academic unit.

7. Conclusion

The study proposes a guided AI reading workflow.
"""


print("==========================================")
print(" SECTION DETECTOR TEST")
print("==========================================")

sections = detect_sections(sample_paper)

for section_name, section in sections.items():

    print()
    print("------------------------------------------")
    print(section_name.upper())
    print("------------------------------------------")

    if section and section.get("found"):

        print("FOUND")
        print("Heading:", section["heading"])
        print("Text:")
        print(section["text"])

    else:

        print("NOT FOUND")


print()
print("==========================================")
print(" GUIDED READING TEST")
print("==========================================")

guided = create_guided_reading(sections)

for section_name, information in guided.items():

    print()
    print(information["title"])

    print("Found:", information["found"])

    print("Reason:")
    print(information["reason"])

    print("Questions:")

    for question in information["questions"]:
        print("-", question)


print()
print("==========================================")
print(" TEST COMPLETE")
print("==========================================")