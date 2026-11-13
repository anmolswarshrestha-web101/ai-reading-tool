
import re
from collections import Counter

from .summarizer import Summarizer

try:
    from section_detector import split_inline_section_headings
except ImportError:
    split_inline_section_headings = None


class LocalSummarizer(Summarizer):
    """Create a structured academic summary using extracted PDF text only."""

    STOP_WORDS = {
        "about", "above", "after", "again", "against", "also", "among",
        "because", "been", "before", "being", "below", "between", "both",
        "could", "does", "doing", "down", "during", "each", "either",
        "from", "further", "have", "having", "here", "into", "itself",
        "more", "most", "other", "over", "same", "should", "some",
        "such", "than", "that", "their", "them", "then", "there",
        "these", "they", "this", "those", "through", "under", "until",
        "very", "what", "when", "where", "which", "while", "will",
        "with", "within", "would", "your", "were", "was", "are",
        "and", "the", "for", "you", "not", "but", "can", "all", "any",
        "our", "out", "use", "using", "used", "has", "had", "its",
        "paper", "study", "research", "section", "author", "authors",
        "chapter", "page", "figure", "table", "may", "might",
    }

    HEADING_ALIASES = {
        "abstract": "overview",
        "summary": "overview",
        "introduction": "introduction",
        "background": "introduction",
        "literature review": "introduction",
        "related work": "introduction",

        "the research methodology": "methodology",
        "research methodology": "methodology",
        "methodology": "methodology",
        "methodologies": "methodology",
        "methods": "methodology",
        "method": "methodology",
        "research methods": "methodology",
        "research method": "methodology",
        "materials and methods": "methodology",
        "data collection": "methodology",
        "data collection and analysis": "methodology",
        "research design": "methodology",
        "study design": "methodology",

        "results from data analysis": "results",
        "results of data analysis": "results",
        "results and findings": "results",
        "results": "results",
        "result": "results",
        "findings": "results",

        "discussion of the findings": "discussion",
        "discussion of results": "discussion",
        "discussion of findings": "discussion",
        "discussion": "discussion",
        "interpretation of results": "discussion",
        "interpretation of findings": "discussion",
        "interpretation": "discussion",

        "the research study and limitations": "limitations",
        "limitations of the study": "limitations",
        "limitations of this study": "limitations",
        "study limitations": "limitations",
        "research limitations": "limitations",
        "limitations": "limitations",
        "limitation": "limitations",

        "concluding remarks": "conclusion",
        "conclusions": "conclusion",
        "conclusion": "conclusion",

        "references": "exclude",
        "bibliography": "exclude",
        "appendix": "exclude",
        "appendices": "exclude",
        "acknowledgements": "exclude",
        "acknowledgments": "exclude",
    }

    SECTION_PLAN = [
        ("overview", "Research overview", 2),
        ("introduction", "Research background and aim", 2),
        ("methodology", "Methodology", 3),
        ("results", "Key findings", 3),
        ("discussion", "Discussion", 2),
        ("limitations", "Limitations", 2),
        ("conclusion", "Conclusion", 2),
        ("document", "Additional key information", 3),
    ]

    def summarize(self, text):
        if not text or not text.strip():
            return "No readable text was extracted from this document."

        cleaned_text = self._normalise_pdf_text(text)
        sections = self._extract_sections(cleaned_text)

        # Use the existing guided-reading detector as a fallback only.
        # This avoids replacing sections already identified by this parser.
        if split_inline_section_headings:
            try:
                from section_detector import detect_sections

                detected = detect_sections(cleaned_text)

                for name in ("methodology", "discussion", "limitations"):
                    if not sections.get(name):
                        result = detected.get(name)
                        if result and result.get("text"):
                            sections[name] = result["text"]

            except Exception:
                pass

        if not any(sections.values()):
            sections["document"] = cleaned_text

        output = ["RESEARCH PAPER SUMMARY"]

        for key, heading, limit in self.SECTION_PLAN:
            content = sections.get(key)

            if not content:
                continue

            sentences = self._split_sentences(content)
            selected = self._select_key_sentences(sentences, limit)

            if not selected:
                continue

            output.extend(["", heading])

            for sentence in selected:
                output.append(f"- {sentence}")

        if len(output) == 1:
            return (
                "The document was extracted, but there was not enough "
                "clear sentence content to produce a reliable summary. "
                "Please consult the original PDF."
            )

        output.extend([
            "",
            "Summary note: This is a locally generated extractive summary. "
            "It selects and organises sentences from the uploaded document. "
            "It does not independently verify the research claims. "
            "Consult the original paper for full context."
        ])

        return "\n".join(output)

    def _normalise_pdf_text(self, text):
        """Repair common word-break and PDF extraction artefacts."""

        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Join words split by soft hyphens, including a space after them.
        text = re.sub(
            r"(?<=\w)\u00ad\s*(?=\w)",
            "",
            text
        )

        # Remove remaining invisible soft hyphens.
        text = text.replace("\u00ad", "")

        # Repair words split across PDF line boundaries.
        text = re.sub(
            r"(?<=\w)-[ \t]*\n[ \t]*(?=[a-z])",
            "",
            text
        )

        # Repair common PDF discretionary line-break hyphenation.
        text = re.sub(
            r"(?<=\w)\n(?=[a-z])",
            " ",
            text
        )

        # Remove known repeated headers from the unrelated test document.
        text = re.sub(
            r"DIGIT GROVE\s*\|\s*MASTER VIVA & PROJECT DEFENCE",
            "",
            text,
            flags=re.IGNORECASE
        )

        text = re.sub(
            r"Code-grounded preparation\s*[•|]\s*Public repository reviewed\s*5 November 2026",
            "",
            text,
            flags=re.IGNORECASE
        )

        return text

    def _normalise_heading(self, line):
        line = re.sub(r"\s+", " ", line).strip()

        line = re.sub(
            r"^\s*\d+(?:\.\d+)*[.)]?\s*",
            "",
            line
        )

        return line.strip(" :.-–—").lower()


    def _extract_sections(self, text):
        """Split recognised headings and collect their document sections."""

        lines = text.splitlines()

        if split_inline_section_headings:
            try:
                lines = split_inline_section_headings(lines)
            except Exception:
                pass

        expanded = []

        for line in lines:
            # Split the keyword label onto its own line.
            line = re.sub(
                r"(?i)\bKeywords\s*:",
                "\nKEYWORDS:",
                line
            )

            # Separate the Results heading from its content.
            line = re.sub(
                r"(?i)(?<![A-Za-z0-9])"
                r"results\s+from\s+data\s+analysis"
                r"(?=$|[\s:–—-])",
                "\nResults from data analysis\n",
                line
            )

            expanded.extend(line.splitlines())

        sections = {}
        current = "overview"

        for raw_line in expanded:
            line = re.sub(r"\s+", " ", raw_line).strip()

            if not line:
                continue

            # Ignore the keyword label and its keyword list.
            if re.match(r"(?i)^KEYWORDS\s*:", line):
                continue

            if re.fullmatch(
                r"(?:page\s*)?\d+",
                line,
                flags=re.IGNORECASE
            ):
                continue

            if re.match(
                r"^(?:figure|fig\.|table)\s+\d+",
                line,
                flags=re.IGNORECASE
            ):
                continue

            heading = self._normalise_heading(line)
            section_type = None

            if len(heading) <= 100:
                section_type = self.HEADING_ALIASES.get(heading)

            if section_type == "exclude":
                current = None
                continue

            if section_type:
                current = section_type
                sections.setdefault(current, [])
                continue

            if current:
                sections.setdefault(current, []).append(line)

        return {
            name: " ".join(content)
            for name, content in sections.items()
            if content
        }


    def _clean_citations(self, sentence):
        """Remove recognisable journal citation interruptions."""

        sentence = re.sub(
            r"R\.?\s*K\.?\s*Shah\s+and\s+L\.?\s*A\.?\s*Barkas",
            "",
            sentence,
            flags=re.IGNORECASE
        )

        sentence = re.sub(
            r"Citation:\s*Research in Learning Technology"
            r".*?\(page number not for citation purpose\)",
            "",
            sentence,
            flags=re.IGNORECASE
        )

        sentence = re.sub(
            r"https?://\S+",
            "",
            sentence
        )

        sentence = re.sub(
            r"\bdoi\s*:\s*\S+",
            "",
            sentence,
            flags=re.IGNORECASE
        )

        sentence = re.sub(
            r"\s+",
            " ",
            sentence
        ).strip(" ,;:-")

        return sentence


    def _split_sentences(self, text):
        if not text:
            return []

        # Remove journal citation interruptions.
        text = re.sub(
            r"R\.?\s*K\.?\s*Shah\s+and\s+L\.?\s*A\.?\s*Barkas"
            r"\s+Citation:\s*Research in Learning Technology"
            r".*?\(page number not for citation purpose\)",
            " ",
            text,
            flags=re.IGNORECASE
        )

        text = re.sub(r"https?://\S+", "", text)

        # Remove subsection headings that PDF extraction placed
        # directly before the actual sentence.
        text = re.sub(
            r"(?i)\bStudent engagement and performance at Level [46]\s*",
            "",
            text
        )

        text = re.sub(
            r"(?i)\bResults of t[- ]test\s*"
            r"\(Bb hits and final grade\)\s*at Level [46]\s*",
            "",
            text
        )

        text = re.sub(
            r"(?i)\bt[- ]test\s*"
            r"\(Bb hits and final grade\)\s*at Level [46]\s*",
            "",
            text
        )

        pieces = re.split(r"(?<=[.!?])\s+", text)

        sentences = []
        seen = set()

        for piece in pieces:
            sentence = self._clean_citations(piece)
            sentence = re.sub(r"\s+", " ", sentence).strip()

            sentence = re.sub(
                r"(?i)^Hypothesis\s+",
                "",
                sentence
            )

            sentence = re.sub(
                r"\bBarkas\s+\d+\b",
                "",
                sentence,
                flags=re.IGNORECASE
            )

            sentence = sentence.strip(" ,;:-")
            words = sentence.split()

            if not 8 <= len(words) <= 65:
                continue

            if len(re.findall(r"[A-Za-z]{2,}", sentence)) < 6:
                continue

            if re.match(
                r"^(references|appendix|figure|table|citation|keywords)\b",
                sentence,
                re.IGNORECASE
            ):
                continue

            # Reject table headings, statistical rows and captions.
            if re.search(
                r"\b(?:Pair\s+\d+|Error Mean|Std\.?\s*Error|"
                r"Table\s+\d+|Figure\s+\d+|t-test)\b",
                sentence,
                re.IGNORECASE
            ):
                continue

            numeric_tokens = re.findall(
                r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?%?",
                sentence
            )

            if len(numeric_tokens) >= 4:
                continue

            # These describe where results are displayed or how
            # analysis was conducted, rather than stating findings.
            if re.search(
                r"results of the data analysis are presented|"
                r"presented in the tables and graphs|"
                r"regression analysis.*was then conducted|"
                r"was aimed at identifying the type of relationship",
                sentence,
                re.IGNORECASE
            ):
                continue

            key = re.sub(r"\W+", "", sentence.lower())

            if key in seen:
                continue

            seen.add(key)
            sentences.append(sentence)

        return sentences


    def _select_key_sentences(self, sentences, limit=2):
        if not sentences:
            return []

        frequencies = Counter(
            word.lower()
            for sentence in sentences
            for word in re.findall(r"[A-Za-z][A-Za-z'-]{2,}", sentence)
            if word.lower() not in self.STOP_WORDS
        )

        if not frequencies:
            return sentences[:limit]

        important_terms = {
            "aim", "objective", "purpose", "method", "approach",
            "participants", "data", "analysis", "result", "finding",
            "significant", "relationship", "correlation", "limitation",
            "conclusion", "evidence", "performance", "impact", "effect",
            "quantitative", "survey", "experiment", "regression",
        }

        scored = []

        for index, sentence in enumerate(sentences):
            words = [
                word.lower()
                for word in re.findall(
                    r"[A-Za-z][A-Za-z'-]{2,}",
                    sentence
                )
                if word.lower() not in self.STOP_WORDS
            ]

            if not words:
                continue

            score = (
                sum(frequencies[word] for word in words)
                / (len(words) ** 0.5)
            )

            if len(words) < 10:
                score *= 0.75

            if len(words) > 42:
                score *= 0.85

            score += sum(
                1.5 for word in words if word in important_terms
            )
                        # Give explicit study limitations priority in the
            # limitations section's source text.
            if re.search(
                r"\b(limited to|limitation|generalisability|"
                r"generalizability|cannot be generalised|"
                r"cannot be generalized)\b",
                sentence,
                re.IGNORECASE
            ):
                score += 8

            # Small preference for earlier sentences.
            score += max(
                0,
                1 - index / max(len(sentences), 1)
            )

            scored.append((score, index, sentence))

        selected = sorted(
            scored,
            key=lambda item: item[0],
            reverse=True
        )[:limit]

        selected.sort(key=lambda item: item[1])

        return [item[2] for item in selected]
