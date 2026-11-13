import re


# ============================================================
# SECTION ALIASES
# ============================================================

SECTION_ALIASES = {
    "methodology": [
        "the research methodology",
        "methodology",
        "methodologies",
        "methods",
        "method",
        "research methodology",
        "research methods",
        "research method",
        "materials and methods",
        "materials & methods",
        "method and materials",
        "methods and materials",
        "experimental method",
        "experimental methods",
        "research design",
        "study design",
        "experimental design",
        "research approach",
        "methodological approach",
        "data collection",
        "data collection and analysis",
        "data analysis",
        "research procedure",
        "research procedures",
        "experimental procedure",
        "experimental procedures",
        "procedure",
        "procedures",
        "participants and methods",
        "participants and procedure",
        "primary research",
    ],

    "discussion": [
        "discussion of the findings",
        "discussion",
        "discussion of results",
        "discussion of findings",
        "interpretation",
        "interpretation of results",
        "interpretation of findings",
        "results and discussion",
        "results & discussion",
        "findings and discussion",
        "findings & discussion",
        "discussion and findings",
        "discussion and results",
    ],

    "limitations": [
        "the research study and limitations",
        "limitations",
        "limitation",
        "limitations of the study",
        "limitations of this study",
        "study limitations",
        "research limitations",
        "limitations of the research",
        "limitations and future work",
        "limitations and future research",
        "limitations and recommendations",
        "future work",
        "future research",
        "future studies",
        "areas for future research",
        "recommendations and future work",
    ],
}


# ============================================================
# COMMON ACADEMIC SECTIONS
# ============================================================

COMMON_SECTIONS = [
    "abstract",
    "introduction",
    "background",
    "literature review",
    "literature",
    "related work",
    "theoretical framework",
    "conceptual framework",
    "research design",
    "study design",
    "results",
    "result",
    "findings",
    "discussion",
    "conclusion",
    "conclusions",
    "methodology",
    "methods",
    "method",
    "limitations",
    "recommendations",
    "future work",
    "future research",
    "references",
    "appendix",
]


# ============================================================
# TEXT NORMALISATION
# ============================================================

def normalise_text(text):
    """
    Normalise whitespace and common punctuation.
    """

    if not text:
        return ""

    text = text.replace("\u2013", "-")
    text = text.replace("\u2014", "-")
    text = text.replace("\u2212", "-")
    text = text.replace("\u00a0", " ")

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# HEADING NORMALISATION
# ============================================================

def normalise_heading(text):
    """
    Convert a heading into a consistent format.

    Examples:

        '3.3 Data Collection and Analysis'
        -> 'data collection and analysis'

        '3. Methodology:'
        -> 'methodology'

        'CHAPTER 3 — PRIMARY RESEARCH'
        -> 'primary research'
    """

    text = normalise_text(text).lower()

    # Remove CHAPTER number.
    text = re.sub(
        r"^\s*chapter\s+\d+\s*[-:.)]?\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    # Remove numbered prefixes:
    #
    # 3.
    # 3.1
    # 3.1.1
    # 3.3:
    # 3.3 -
    # 3.3)

    text = re.sub(
        r"^\s*\d+(?:\.\d+)*[\s.:\-)]*",
        "",
        text
    )

    # Remove trailing punctuation.
    text = re.sub(
        r"[:\-–—]+$",
        "",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# NUMBERING HELPERS
# ============================================================

def get_heading_numbering(line):
    """
    Return numeric heading levels.

    Examples:

        3. Methodology
        -> [3]

        3.3 Data Collection
        -> [3, 3]

        3.1.1 Market Research
        -> [3, 1, 1]
    """

    line = normalise_text(line)

    match = re.match(
        r"^\s*(\d+(?:\.\d+)*)(?:[\s.:\-)]|$)",
        line
    )

    if not match:
        return None

    return [
        int(number)
        for number in match.group(1).split(".")
    ]


def get_heading_level(line):
    numbering = get_heading_numbering(line)

    if numbering is None:
        return None

    return len(numbering)


# ============================================================
# CHAPTER HELPERS
# ============================================================

def get_chapter_number(line):
    """
    Get the chapter number from either:

        3. Methodology

    or:

        CHAPTER 3 — PRIMARY RESEARCH
    """

    numbering = get_heading_numbering(line)

    if numbering is not None:
        return numbering[0]

    match = re.match(
        r"^\s*chapter\s+(\d+)\b",
        line.strip(),
        re.IGNORECASE
    )

    if match:
        return int(match.group(1))

    return None


def is_numbered_heading(line):
    return get_heading_numbering(line) is not None


def is_chapter_heading(line):
    return bool(
        re.match(
            r"^\s*chapter\s+\d+\b",
            line.strip(),
            re.IGNORECASE
        )
    )


# ============================================================
# SECTION TYPE DETECTION
# ============================================================

def detect_section_type(heading):
    """
    Determine whether a heading represents:

        methodology
        discussion
        limitations
    """

    normalised = normalise_heading(heading)

    for section_type, aliases in SECTION_ALIASES.items():

        for alias in aliases:

            if normalised == alias:
                return section_type

    return None


# ============================================================
# GENERAL HEADING DETECTION
# ============================================================

def looks_like_heading(line):
    """
    Basic protection against treating normal paragraphs
    as headings.
    """

    line = normalise_text(line)

    if not line:
        return False

    if len(line) > 120:
        return False

    words = line.split()

    if len(words) > 15:
        return False

    # Normal sentences ending in a period are usually
    # paragraphs rather than headings.

    if line.endswith("."):

        if not re.match(
            r"^\s*\d+(?:\.\d+)*[\s.:\-)]",
            line
        ) and not is_chapter_heading(line):

            return False

    return True


# ============================================================
# ACADEMIC SECTION HEADING DETECTION
# ============================================================

def looks_like_any_section_heading(line):

    line = normalise_text(line)

    if not looks_like_heading(line):
        return False

    normalised = normalise_heading(line)

    # Explicit common academic section.
    if normalised in COMMON_SECTIONS:
        return True

    # Explicit methodology/discussion/limitations alias.
    if detect_section_type(line) is not None:
        return True

    # Numbered academic heading.
    if is_numbered_heading(line):
        return True

    # Chapter-style heading.
    if is_chapter_heading(line):
        return True

    return False


# ============================================================
# SECTION BOUNDARY DETECTION
# ============================================================

def is_section_boundary(candidate, starting_heading):

    candidate = normalise_text(candidate)
    starting_heading = normalise_text(starting_heading)

    if not looks_like_any_section_heading(candidate):
        return False

    starting_numbering = get_heading_numbering(
        starting_heading
    )

    candidate_numbering = get_heading_numbering(
        candidate
    )

    starting_chapter = get_chapter_number(
        starting_heading
    )

    candidate_chapter = get_chapter_number(
        candidate
    )

    # --------------------------------------------------------
    # Different chapter ends current section.
    # --------------------------------------------------------

    if (
        starting_chapter is not None
        and candidate_chapter is not None
        and candidate_chapter != starting_chapter
    ):
        return True

    # --------------------------------------------------------
    # Both headings use numeric numbering.
    # --------------------------------------------------------

    if (
        starting_numbering is not None
        and candidate_numbering is not None
    ):

        starting_level = len(
            starting_numbering
        )

        candidate_level = len(
            candidate_numbering
        )

        # Deeper subsection belongs inside current section.

        if candidate_level > starting_level:
            return False

        # Same or higher level ends current section.

        return True

    # --------------------------------------------------------
    # Important named section.
    # --------------------------------------------------------

    candidate_type = detect_section_type(
        candidate
    )

    if candidate_type is not None:
        return True

    # --------------------------------------------------------
    # Common academic section.
    # --------------------------------------------------------

    candidate_normalised = normalise_heading(
        candidate
    )

    if candidate_normalised in COMMON_SECTIONS:
        return True

    # --------------------------------------------------------
    # Unnumbered section followed by numbered heading.
    # --------------------------------------------------------

    if (
        starting_numbering is None
        and candidate_numbering is not None
    ):

        if len(candidate_numbering) == 1:
            return True

        return False

    return False


# ============================================================
# FALLBACK SECTION SEARCH
# ============================================================


def find_section_heading_in_text(text, aliases):
    """
    Find a section heading even when its first paragraph
    appears on the same line.
    Returns (line_index, heading_text, inline_text).
    """
    lines = text.splitlines()

    for index, raw_line in enumerate(lines):
        line = normalise_text(raw_line)

        if not line:
            continue

        normalised = normalise_heading(line)

        for alias in sorted(aliases, key=len, reverse=True):
            if normalised == alias:
                return index, line, ""

            if normalised.startswith(alias + " "):
                cleaned_line = re.sub(
                    r"^\s*chapter\s+\d+\s*[-:.)]?\s*",
                    "",
                    line,
                    flags=re.IGNORECASE
                )

                cleaned_line = re.sub(
                    r"^\s*\d+(?:\.\d+)*[\s.:\-)]*",
                    "",
                    cleaned_line
                )

                heading_text = cleaned_line[:len(alias)].strip()
                inline_text = cleaned_line[len(alias):].strip(
                    " \t:–—-"
                )

                return index, heading_text, inline_text

    return None, None, None




def split_inline_section_headings(lines):
    """
    Split academic section headings embedded in continuous
    PDF text, including headings following page-header artefacts.
    """

    expanded_lines = []

    boundary_headings = set(COMMON_SECTIONS) | {
        "abstract",
        "introduction",
        "literature review",
        "related work",
        "background",
        "results",
        "result",
        "findings",
        "conclusion",
        "conclusions",
        "references",
        "appendix",
        "acknowledgements",
        "acknowledgments",
        "future research",
        "future work",
    }

    aliases = sorted(
        {
            alias
            for section_aliases in SECTION_ALIASES.values()
            for alias in section_aliases
        } | boundary_headings,
        key=len,
        reverse=True
    )

    for raw_line in lines:
        line = normalise_text(raw_line)

        if not line:
            expanded_lines.append(raw_line)
            continue

        matches = []

        for alias in aliases:
            escaped_alias = re.escape(alias).replace(
                r"\ ",
                r"\s+"
            )

            pattern = (
                r"(?<![A-Za-z0-9])"
                + escaped_alias
                + r"(?=$|[\s:–—-])"
            )

            for match in re.finditer(
                pattern,
                line,
                flags=re.IGNORECASE
            ):
                prefix = line[:match.start()].rstrip()
                suffix = line[match.end():].lstrip()

                normal_heading_boundary = (
                    not prefix
                    or prefix.endswith((".", "!", "?"))
                )

                # PDF page headers sometimes interrupt the
                # sentence before a genuine section heading.
                title_case_boundary = (
                    bool(prefix)
                    and bool(suffix)
                    and match.group()[0].isupper()
                    and suffix[0].isupper()
                    and bool(re.search(
                        r"\bPage\s+\d+\s+of\s+\d+\b",
                        prefix,
                        flags=re.IGNORECASE
                    ))
                )

                if (
                    normal_heading_boundary
                    or title_case_boundary
                ):
                    matches.append(match)

        matches.sort(
            key=lambda item: (
                item.start(),
                -(item.end() - item.start())
            )
        )

        selected = []
        last_end = -1

        for match in matches:
            if match.start() < last_end:
                continue

            selected.append(match)
            last_end = match.end()

        if not selected:
            expanded_lines.append(raw_line)
            continue

        cursor = 0

        for match in selected:
            prefix = line[cursor:match.start()].strip()

            if prefix:
                expanded_lines.append(prefix)

            heading = match.group().strip()

            if heading:
                expanded_lines.append(heading)

            cursor = match.end()

        remainder = line[cursor:].strip(" \t:–—-")

        if remainder:
            expanded_lines.append(remainder)

    return expanded_lines

def detect_sections(text):
    """Detect methodology, discussion and limitations sections."""

    if not text:
        return {
            "methodology": None,
            "discussion": None,
            "limitations": None,
        }

    lines = split_inline_section_headings(text.splitlines())

    detected = {
        "methodology": None,
        "discussion": None,
        "limitations": None,
    }

    important_headings = []

    # --------------------------------------------------------
    # Find explicit important headings.
    # --------------------------------------------------------

    for index, raw_line in enumerate(lines):
        line = normalise_text(raw_line)

        if not line or not looks_like_heading(line):
            continue

        section_type = detect_section_type(line)

        if section_type is not None:
            important_headings.append({
                "type": section_type,
                "heading": line,
                "line_index": index,
            })

    # --------------------------------------------------------
    # Extract sections.
    # --------------------------------------------------------

    for heading in important_headings:
        section_type = heading["type"]
        start_index = heading["line_index"]
        end_index = len(lines)

        for index in range(start_index + 1, len(lines)):
            candidate = normalise_text(lines[index])

            if not candidate:
                continue

            if is_section_boundary(candidate, heading["heading"]):
                end_index = index
                break

        section_text = "\n".join(
            normalise_text(line)
            for line in lines[start_index + 1:end_index]
            if normalise_text(line)
        ).strip()

        if section_text and (
            detected[section_type] is None
            or not detected[section_type].get("text")
        ):
            detected[section_type] = {
                "heading": heading["heading"],
                "text": section_text,
                "found": True,
            }


    # --------------------------------------------------------
    # FALLBACK:
    # If the PDF extractor did not preserve the heading
    # cleanly, search the complete text for aliases.
    # --------------------------------------------------------

    transformed_text = "\n".join(lines)

    for section_type, aliases in SECTION_ALIASES.items():
        if detected[section_type] is not None:
            continue

        heading_index, heading_text, inline_text = (
            find_section_heading_in_text(transformed_text, aliases)
        )

        if heading_index is None:
            continue

        start_index = heading_index + 1
        end_index = len(lines)

        for index in range(start_index, len(lines)):
            candidate = normalise_text(lines[index])

            if not candidate:
                continue

            candidate_type = detect_section_type(candidate)

            if candidate_type is not None and candidate_type != section_type:
                end_index = index
                break

            if (
                is_numbered_heading(candidate)
                and len(get_heading_numbering(candidate)) == 1
            ):
                end_index = index
                break

        section_lines = [
            normalise_text(line)
            for line in lines[start_index:end_index]
            if normalise_text(line)
        ]

        if inline_text:
            section_lines.insert(0, inline_text)

        section_text = "\n".join(section_lines).strip()

        if section_text:
            detected[section_type] = {
                "heading": heading_text,
                "text": section_text,
                "found": True,
            }

    # --------------------------------------------------------
    # LIMITATIONS FALLBACK:
    # Some papers discuss limitations inside a paragraph
    # rather than using a standalone "Limitations" heading.
    # Prefer that actual passage over a short "Future studies"
    # subsection detected earlier.
    # --------------------------------------------------------

    limitations_match = re.search(
        r"\bthis study has limitations\b",
        text,
        flags=re.IGNORECASE
    )

    existing_limitations = detected.get("limitations")

    if limitations_match and (
        existing_limitations is None
        or len(existing_limitations.get("text", "")) < 1000
    ):
        limitations_text = text[limitations_match.start():]

        references_match = re.search(
            r"\b(?:References|Bibliography)\b",
            limitations_text,
            flags=re.IGNORECASE
        )

        if references_match:
            limitations_text = limitations_text[:references_match.start()]

        limitations_text = normalise_text(limitations_text)

        if len(limitations_text) >= 300:
            detected["limitations"] = {
                "heading": "Study limitations",
                "text": limitations_text,
                "found": True,
            }

    return detected


# ============================================================
# GUIDED READING
# ============================================================


def create_guided_reading(sections):
    templates = {
        "methodology": {
            "title": "Methodology",
            "reason": "Read this section to understand how the research was designed and carried out.",
            "categories": [
                (
                    ["quantitative approach", "quantitative method", "qualitative", "mixed method"],
                    "Why was this research approach suitable for investigating the study?"
                ),
                (
                    ["secondary data", "data collection", "attendance records", "survey", "interview", "blackboard"],
                    "What data did the researchers use, and how was it collected?"
                ),
                (
                    ["one undergraduate", "one course module", "two levels", "civil engineering programme", "participants", "sample", "cohort"],
                    "How were the research subjects or study groups represented?"
                ),
                (
                    ["statistical", "correlation", "regression", "analysis", "measured"],
                    "How did the researchers analyse or measure the information they collected?"
                ),
            ],
        },
        "discussion": {
            "title": "Discussion",
            "reason": "Read this section to understand how the authors interpret the results and explain their significance.",
            "categories": [
                (
                    ["positive correlation", "significant", "key finding", "findings"],
                    "What is the most important finding, and what does it suggest?"
                ),
                (
                    ["level 4", "level 6", "attendance", "insignificant", "different"],
                    "What differences did the researchers find between the groups or levels?"
                ),
                (
                    ["regression", "linear effect", "statistical analysis", "relationship"],
                    "What does the statistical analysis reveal about the relationship being studied?"
                ),
                (
                    ["online activities", "improve", "other subject", "lab-based", "field-based", "implication"],
                    "What practical implications do the authors draw from these findings?"
                ),
            ],
        },
        "limitations": {
            "title": "Limitations",
            "reason": "Read this section to understand the boundaries of the study and how they may affect its conclusions.",
            "categories": [
                (
                    ["one undergraduate", "one course module", "two levels", "civil engineering programme"],
                    "How does the limited scope of this study affect its conclusions?"
                ),
                (
                    ["not possible", "cannot", "any impact", "cause", "impact on"],
                    "Why can the researchers not claim that the observed relationship proves an impact?"
                ),
                (
                    ["generalisability", "generalizability", "other subject areas"],
                    "Why might these findings not apply to students in other subject areas?"
                ),
                (
                    ["concentrated on", "exploring the relationship", "without further examination"],
                    "What aspect of this research should be examined more broadly in future studies?"
                ),
            ],
        },
    }

    guidance = {}

    for section_type, info in templates.items():
        section = (sections or {}).get(section_type)
        found = bool(
            section
            and section.get("found")
            and section.get("text", "").strip()
        )
        section_text = section.get("text", "") if found else ""

        cleaned_text = section_text.replace("\xad", "")

        # Remove journal citation and page-header artefacts.
        cleaned_text = re.sub(
            r"(?i)research in learning technology\s+citation:.*?page number not for citation purpose\)",
            " ",
            cleaned_text,
            flags=re.DOTALL
        )

        # Remove broken author/footer fragments.
        cleaned_text = re.sub(
            r"(?i)\bBarkas\s+\d+\s*",
            " ",
            cleaned_text
        )

        # Remove figure, table and their captions.
        cleaned_text = re.sub(
            r"(?i)\b(?:figure|fig\.|table)\s*\d+\.?\s*(?:[^.!?]*[.!?])?",
            " ",
            cleaned_text
        )

        cleaned_text = re.sub(r"\s+", " ", cleaned_text)

        raw_sentences = re.split(
            r"(?<=[.!?])\s+",
            cleaned_text
        )

        candidates = []
        seen = set()

        for raw_sentence in raw_sentences:
            sentence = raw_sentence.strip(" \t\r\n-•")
            words = sentence.split()

            if len(words) < 8 or len(words) > 55:
                continue

            if re.fullmatch(
                r"(?:page\s*)?\d+",
                sentence,
                flags=re.IGNORECASE
            ):
                continue

            if re.search(
                r"(?i)(?:citation:|doi:|page number not for citation)",
                sentence
            ):
                continue

            if re.match(
                r"(?i)^(?:figure|fig\.|table|appendix|references)\b",
                sentence
            ):
                continue

            key = re.sub(r"\W+", "", sentence.lower())

            if key and key not in seen:
                seen.add(key)
                candidates.append(sentence)

        selected = []
        used = set()

        if found:
            for keywords, prompt in info["categories"]:
                ranked = []

                for sentence in candidates:
                    key = re.sub(r"\W+", "", sentence.lower())

                    if key in used:
                        continue

                    lower_sentence = sentence.lower()
                    score = sum(
                        1 for keyword in keywords
                        if keyword in lower_sentence
                    )

                    if score > 0:
                        ranked.append((score, sentence))

                if ranked:
                    ranked.sort(
                        key=lambda item: (
                            item[0],
                            -abs(len(item[1].split()) - 25)
                        ),
                        reverse=True
                    )

                    evidence = ranked[0][1]
                    key = re.sub(r"\W+", "", evidence.lower())

                    selected.append((prompt, evidence))
                    used.add(key)

        questions = [
            f'{prompt}\nDocument detail: “{evidence}”'
            for prompt, evidence in selected[:4]
        ]

        guidance[section_type] = {
            "title": info["title"],
            "heading": section.get("heading") if found else None,
            "reason": info["reason"] if found else (
                f"No clear {info['title']} section was identified in the uploaded document. "
                "Questions were not invented for a section that could not be found."
            ),
            "questions": questions,
            "text": section_text,
            "found": found,
        }

    return guidance
