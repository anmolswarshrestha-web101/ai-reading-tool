const API_URL = "http://127.0.0.1:5000";

let loggedInUser = null;
let currentPaperId = null;
let currentSessionId = null;
let guidedReadingData = null;

let guidedState = {
    methodology: false,
    discussion: false,
    limitations: false
};

let currentQuiz = null;


// ============================================================
// DOM ELEMENTS
// ============================================================

const sidebarUsername =
    document.getElementById("sidebarUsername");

const sidebarAvatar =
    document.getElementById("sidebarAvatar");

const dashboardSection =
    document.getElementById("dashboardSection");

const uploadSection =
    document.getElementById("uploadSection");

const readingSection =
    document.getElementById("readingSection");

const historySection =
    document.getElementById("historySection");

const guidedSection =
    document.getElementById("guidedSection");

const quizSection =
    document.getElementById("quizSection");

const questionSection =
    document.getElementById("questionSection");

const completionSection =
    document.getElementById("completionSection");

const startReadingButton =
    document.getElementById("startReadingButton");

const dashboardHistoryButton =
    document.getElementById("dashboardHistoryButton");

const pdfFile =
    document.getElementById("pdfFile");

const selectedFile =
    document.getElementById("selectedFile");

const uploadButton =
    document.getElementById("uploadButton");

const uploadStatus =
    document.getElementById("uploadStatus");

const paperFilename =
    document.getElementById("paperFilename");

const paperId =
    document.getElementById("paperId");

const sessionId =
    document.getElementById("sessionId");

const summaryButton =
    document.getElementById("summaryButton");

const summaryOutput =
    document.getElementById("summaryOutput");

const paperQuestion =
    document.getElementById("paperQuestion");

const askQuestionButton =
    document.getElementById("askQuestionButton");

const questionResult =
    document.getElementById("questionResult");

const guidedContent =
    document.getElementById("guidedContent");

const quizContainer =
    document.getElementById("quizContainer");

const submitQuizButton =
    document.getElementById("submitQuizButton");

const quizResult =
    document.getElementById("quizResult");

const finishReadingButton =
    document.getElementById("finishReadingButton");

const historyOutput =
    document.getElementById("historyOutput");

const logoutButton =
    document.getElementById("logoutButton");


// ============================================================
// API HELPER
// ============================================================

async function apiRequest(endpoint, options = {}) {

    const requestOptions = {
        credentials: "include",
        ...options
    };

    if (
        requestOptions.body &&
        typeof requestOptions.body !== "string" &&
        !(requestOptions.body instanceof FormData)
    ) {
        requestOptions.headers = {
            "Content-Type": "application/json",
            ...(requestOptions.headers || {})
        };

        requestOptions.body =
            JSON.stringify(requestOptions.body);
    }

    const response =
        await fetch(
            API_URL + endpoint,
            requestOptions
        );

    let data = {};

    try {
        data = await response.json();
    } catch (error) {
        data = {};
    }

    if (!response.ok) {
        throw new Error(
            data.error ||
            data.message ||
            "Something went wrong. Please try again."
        );
    }

    return data;
}


// ============================================================
// CURRENT PAPER HELPER
// ============================================================

function getCurrentPaperId() {

    if (
        currentPaperId !== null &&
        currentPaperId !== undefined &&
        String(currentPaperId).trim() !== ""
    ) {
        return currentPaperId;
    }

    if (
        paperId &&
        paperId.textContent &&
        paperId.textContent.trim() !== ""
    ) {
        currentPaperId =
            paperId.textContent.trim();

        return currentPaperId;
    }

    return null;
}


// ============================================================
// SECTION / NAVIGATION HELPERS
// ============================================================

function hideAllSections() {

    const sections = [
        dashboardSection,
        uploadSection,
        readingSection,
        historySection
    ];

    sections.forEach((section) => {

        if (section) {
            section.classList.add("hidden");
        }

    });
}


function showOnlySection(section) {

    hideAllSections();

    if (section) {
        section.classList.remove("hidden");
    }
}


function updatePageTitle(title) {

    const pageTitle =
        document.getElementById("pageTitle");

    if (pageTitle) {
        pageTitle.textContent = title;
    }
}


function setActiveNavigation(sectionName) {

    const navButtons =
        document.querySelectorAll(".nav-button");

    navButtons.forEach((button) => {

        button.classList.toggle(
            "active",
            button.dataset.section === sectionName
        );

    });
}


// ============================================================
// DASHBOARD
// ============================================================

function showDashboard() {

    showOnlySection(
        dashboardSection
    );

    updatePageTitle(
        "Dashboard"
    );

    setActiveNavigation(
        "dashboardSection"
    );

    if (guidedSection) {
        guidedSection.classList.add("hidden");
    }

    if (questionSection) {
        questionSection.classList.add("hidden");
    }

    if (quizSection) {
        quizSection.classList.add("hidden");
    }

    if (completionSection) {
        completionSection.classList.add("hidden");
    }

    loadDashboardHistory();
}


async function loadDashboardHistory() {

    try {

        const data = await apiRequest("/history");

        if (!data) {
            return;
        }

        const papers =
            data.history ||
            data.papers ||
            data ||
            [];

        if (!Array.isArray(papers)) {
            return;
        }

        const recentPaper = papers[0];

        const recentTitle =
            document.getElementById("recentPaperTitle");

        const recentMeta =
            document.getElementById("recentPaperMeta");

        if (recentPaper && recentTitle) {

            recentTitle.textContent =
                recentPaper.filename ||
                recentPaper.title ||
                "No recent paper";
        }

        if (recentPaper && recentMeta) {

            const date =
                recentPaper.started_at ||
                recentPaper.created_at ||
                recentPaper.uploaded_at ||
                "Recently opened";

            const score =
                Number(recentPaper.score);

            const total =
                Number(recentPaper.total_questions);

            if (
                recentPaper.score !== null &&
                recentPaper.score !== undefined &&
                total > 0
            ) {

                const percentage =
                    Math.round((score / total) * 100);

                recentMeta.textContent =
                    `${date} · Quiz: ${score}/${total} (${percentage}%)`;

            } else {

                recentMeta.textContent =
                    `${date} · Quiz not completed`;
            }
        }

    } catch (error) {

        console.log(
            "Dashboard history:",
            error.message
        );
    }
}




// ============================================================
// UPLOAD
// ============================================================

function showUpload() {

    showOnlySection(
        uploadSection
    );

    updatePageTitle(
        "Upload Paper"
    );

    setActiveNavigation(
        "uploadSection"
    );

    if (guidedSection) {
        guidedSection.classList.add("hidden");
    }

    if (questionSection) {
        questionSection.classList.add("hidden");
    }

    if (quizSection) {
        quizSection.classList.add("hidden");
    }

    if (completionSection) {
        completionSection.classList.add("hidden");
    }
}


if (pdfFile) {

    pdfFile.addEventListener(
        "change",
        () => {

            const file =
                pdfFile.files[0];

            if (!file) {

                if (selectedFile) {
                    selectedFile.textContent =
                        "No file selected";
                }

                return;
            }

            if (selectedFile) {
                selectedFile.textContent =
                    file.name;
            }

            if (uploadStatus) {
                uploadStatus.textContent = "";
                uploadStatus.className = "";
            }

        }
    );
}


async function uploadPaper() {

    if (
        !pdfFile ||
        !pdfFile.files.length
    ) {

        if (uploadStatus) {

            uploadStatus.textContent =
                "Please select a PDF file first.";

            uploadStatus.className =
                "error-message";
        }

        return;
    }

    const file =
        pdfFile.files[0];

    if (
        !file.name
            .toLowerCase()
            .endsWith(".pdf")
    ) {

        if (uploadStatus) {

            uploadStatus.textContent =
                "Only PDF files are allowed.";

            uploadStatus.className =
                "error-message";
        }

        return;
    }

    const formData =
        new FormData();

    formData.append(
        "file",
        file
    );

    if (uploadStatus) {

        uploadStatus.textContent =
            "Uploading and processing your paper...";

        uploadStatus.className = "";
    }

    if (uploadButton) {

        uploadButton.disabled =
            true;

        uploadButton.textContent =
            "Processing...";
    }

    try {

        const data =
            await apiRequest(
                "/upload",
                {
                    method: "POST",
                    body: formData
                }
            );

        currentPaperId =
            data.paper_id ||
            data.id ||
            (
                data.paper &&
                data.paper.id
            );

        if (
            paperId &&
            currentPaperId
        ) {
            paperId.textContent =
                currentPaperId;
        }

        if (uploadStatus) {

            uploadStatus.textContent =
                data.message ||
                "Paper uploaded successfully.";

            uploadStatus.className =
                "success-message";
        }

        if (
            data.filename &&
            paperFilename
        ) {
            paperFilename.textContent =
                data.filename;
        }

        if (currentPaperId) {

            await startReadingSession(
                currentPaperId
            );

        }

    } catch (error) {

        console.error(
            "Upload error:",
            error
        );

        if (uploadStatus) {

            uploadStatus.textContent =
                error.message;

            uploadStatus.className =
                "error-message";
        }

    } finally {

        if (uploadButton) {

            uploadButton.disabled =
                false;

            uploadButton.textContent =
                "Upload & Start Reading";
        }
    }
}


// ============================================================
// READING SESSION
// ============================================================

async function startReadingSession(id) {

    try {

        const data =
            await apiRequest(
                "/session/start/" + id,
                {
                    method: "POST"
                }
            );

        currentPaperId =
            id;

        currentSessionId =
            data.session_id ||
            data.id ||
            null;

        if (paperId) {
            paperId.textContent =
                currentPaperId;
        }

        if (
            sessionId &&
            currentSessionId
        ) {
            sessionId.textContent =
                currentSessionId;
        }

        if (
            data.filename &&
            paperFilename
        ) {
            paperFilename.textContent =
                data.filename;
        }

        showReading();

        await loadGuidedReading(
            currentPaperId
        );

    } catch (error) {

        console.error(
            "Session start error:",
            error
        );

        if (uploadStatus) {

            uploadStatus.textContent =
                error.message;

            uploadStatus.className =
                "error-message";
        }
    }
}


function showReading() {

    showOnlySection(
        readingSection
    );

    updatePageTitle(
        "Academic Reading"
    );

    setActiveNavigation("");

    if (guidedSection) {
        guidedSection.classList.remove(
            "hidden"
        );
    }

    if (questionSection) {
        questionSection.classList.remove(
            "hidden"
        );
    }

    if (quizSection) {
        quizSection.classList.remove(
            "hidden"
        );
    }

    if (completionSection) {
        completionSection.classList.add(
            "hidden"
        );
    }

    resetQuizToLockedState();
}


// ============================================================
// SUMMARY
// ============================================================


async function loadSummary() {
    const id = getCurrentPaperId();

    if (!id) {
        if (summaryOutput) {
            summaryOutput.textContent =
                "No paper is currently selected.";
        }
        return;
    }

    if (summaryOutput) {
        summaryOutput.textContent =
            "Generating your AI summary. Longer papers may take 10–15 seconds. Please wait...";
        summaryOutput.classList.add("summary-loading");
    }

    if (summaryButton) {
        summaryButton.disabled = true;
        summaryButton.textContent = "Generating...";
    }

    try {
        const data = await apiRequest(
            "/summarize/" + id,
            { method: "POST" }
        );

        const summary =
            data.summary ||
            data.text ||
            data.result ||
            "No summary was returned.";

        if (summaryOutput) {
            summaryOutput.textContent = summary;
        }
    } catch (error) {
        console.error("Summary error:", error);

        if (summaryOutput) {
            summaryOutput.textContent =
                "Unable to generate summary: " + error.message;
        }
    } finally {
        if (summaryOutput) {
            summaryOutput.classList.remove("summary-loading");
        }

        if (summaryButton) {
            summaryButton.disabled = false;
            summaryButton.textContent = "Generate AI Summary";
        }
    }
}



// ============================================================
// GUIDED READING
// ============================================================

async function loadGuidedReading(id) {

    if (!id) {
        return;
    }

    if (guidedContent) {

        guidedContent.innerHTML = `
            <div class="guided-loading">
                <div class="guided-loading-icon">✦</div>

                <h3>
                    Preparing your guided reading
                </h3>

                <p>
                    Analysing the methodology,
                    discussion and limitations...
                </p>
            </div>
        `;
    }

    guidedState = {
        methodology: false,
        discussion: false,
        limitations: false
    };

    resetQuizToLockedState();

    try {

        const data =
            await apiRequest(
                "/guided-reading/" + id
            );

        /*
         * IMPORTANT FIX:
         *
         * Flask returns:
         *
         * {
         *     "paper_id": 1,
         *     "guided_reading": {
         *         "methodology": {...},
         *         "discussion": {...},
         *         "limitations": {...}
         *     }
         * }
         *
         * The old code stored the entire response,
         * so it could not find methodology/discussion/
         * limitations.
         */

        guidedReadingData =
            data.guided_reading ||
            data;

        renderGuidedReading();

    } catch (error) {

        console.error(
            "Guided reading error:",
            error
        );

        if (guidedContent) {

            guidedContent.innerHTML = `
                <div class="error-message">
                    Unable to load guided reading.
                    ${escapeHtml(
                        error.message
                    )}
                </div>
            `;
        }
    }
}


function getGuidedSectionData(
    sectionName
) {

    if (!guidedReadingData) {
        return null;
    }

    if (
        guidedReadingData[sectionName] !==
        undefined
    ) {

        return guidedReadingData[
            sectionName
        ];
    }

    if (
        guidedReadingData.sections &&
        guidedReadingData.sections[
            sectionName
        ] !== undefined
    ) {

        return guidedReadingData.sections[
            sectionName
        ];
    }

    return null;
}


function normaliseQuestions(
    sectionData
) {

    if (!sectionData) {
        return [];
    }

    if (
        Array.isArray(
            sectionData.questions
        )
    ) {

        return sectionData.questions;
    }

    if (
        Array.isArray(sectionData)
    ) {

        return sectionData;
    }

    return [];
}


function getSectionTitle(
    sectionName
) {

    const titles = {
        methodology: "Methodology",
        discussion: "Discussion",
        limitations: "Limitations"
    };

    return (
        titles[sectionName] ||
        sectionName
    );
}


function getSectionIcon(
    sectionName
) {

    const icons = {
        methodology: "◈",
        discussion: "◉",
        limitations: "△"
    };

    return (
        icons[sectionName] ||
        "•"
    );
}


function getSectionExplanation(
    sectionData
) {

    if (!sectionData) {
        return "";
    }

    /*
     * Backend calls this field "reason".
     */

    return (
        sectionData.reason ||
        sectionData.explanation ||
        sectionData.description ||
        sectionData.summary ||
        ""
    );
}


function getQuestionText(
    question
) {

    if (
        typeof question ===
        "string"
    ) {

        return question;
    }

    if (!question) {
        return "";
    }

    return (
        question.question ||
        question.prompt ||
        question.text ||
        ""
    );
}


function renderGuidedReading() {

    if (!guidedContent) {
        return;
    }

    const sectionNames = [
        "methodology",
        "discussion",
        "limitations"
    ];

    let html = `
        <div class="guided-progress">

            <div class="guided-progress-top">

                <div>

                    <div class="guided-progress-title">
                        Guided Reading Progress
                    </div>

                    <div class="guided-progress-subtitle">
                        Complete all three sections
                        before taking the quiz.
                    </div>

                </div>

                <div
                    id="guidedProgressStatus"
                    class="guided-progress-status"
                >
                    0 of 3 sections completed
                </div>

            </div>

            <div class="guided-progress-bar">

                <div
                    id="guidedProgressFill"
                    class="guided-progress-fill"
                ></div>

            </div>

        </div>
    `;

    sectionNames.forEach(
        (sectionName, index) => {

            const sectionData =
                getGuidedSectionData(
                    sectionName
                );

            const title =
                getSectionTitle(
                    sectionName
                );

            const icon =
                getSectionIcon(
                    sectionName
                );

            const explanation =
                getSectionExplanation(
                    sectionData
                );

            const questions =
                normaliseQuestions(
                    sectionData
                );

            const found =
                sectionData &&
                sectionData.found;

            html += `
                <article
                    class="guided-card"
                    data-guided-section="${sectionName}"
                >

                    <div class="guided-card-number">
                        0${index + 1}
                    </div>

                    <div class="guided-card-header">

                        <div class="guided-card-icon">
                            ${icon}
                        </div>

                        <div class="guided-card-heading">

                            <h3>
                                ${escapeHtml(title)}
                            </h3>

                            <div class="guided-card-purpose">
                                Reflect on this part of the research paper
                            </div>

                        </div>

                        <div
                            class="guided-card-complete"
                            id="${sectionName}Complete"
                            aria-label="${escapeHtml(title)} completion status"
                        >
                            ✓
                        </div>

                    </div>

                    ${
                        found
                            ? `
                                <div class="guided-found">
                                    <span>✓</span>
                                    <div>
                                        <strong>Section identified</strong>
                                        <p>
                                            Relevant content was detected
                                            in your paper.
                                        </p>
                                    </div>
                                </div>
                            `
                            : `
                                <div class="guided-not-found">
                                    <div>
                                        <strong>Section not clearly identified</strong>
                                        <p>
                                            No clear ${escapeHtml(title)}
                                            heading was detected automatically.
                                            You can still answer the questions
                                            using the relevant parts of your paper.
                                        </p>
                                    </div>
                                </div>
                            `
                    }

                    ${
                        explanation
                            ? `
                                <div class="guided-explanation">
                                    ${formatText(
                                        explanation
                                    )}
                                </div>
                            `
                            : ""
                    }

                    <div class="guided-prompts">
            `;

            if (
                questions.length ===
                0
            ) {

                html += `
                    <div class="guided-empty">
                        No guided questions were
                        generated for this section.
                    </div>
                `;

            } else {

                questions.forEach(
                    (
                        question,
                        questionIndex
                    ) => {

                        const questionText =
                            getQuestionText(
                                question
                            );

                        html += `
                            <div class="guided-question">

                                <div class="guided-question-number">
                                    ${questionIndex + 1}
                                </div>

                                <div class="guided-question-body">

                                    <div class="guided-question-text">
                                        ${escapeHtml(
                                            questionText
                                        )}
                                    </div>

                                    <textarea
                                        class="guided-answer"
                                        data-section="${sectionName}"
                                        placeholder="Write your answer here..."
                                        rows="4"
                                    ></textarea>

                                </div>

                            </div>
                        `;
                    }
                );
            }

            html += `
                    </div>

                    <button
                        type="button"
                        class="guided-check"
                        data-section="${sectionName}"
                    >
                        <span>✓</span>

                        Mark ${escapeHtml(title)}
                        as complete
                    </button>

                </article>
            `;
        }
    );

    guidedContent.innerHTML =
        html;

    const checkButtons =
        guidedContent.querySelectorAll(
            ".guided-check"
        );

    checkButtons.forEach(
        (button) => {

            button.addEventListener(
                "click",
                () => {

                    checkGuidedAnswers(
                        button.dataset.section
                    );

                }
            );

        }
    );

    updateGuidedProgress();
}

function checkGuidedAnswers(
    sectionName
) {

    if (!sectionName) {
        return;
    }

    const card =
        guidedContent &&
        guidedContent.querySelector(
            '[data-guided-section="' +
            sectionName +
            '"]'
        );

    if (!card) {
        return;
    }

    const answers =
        card.querySelectorAll(
            ".guided-answer"
        );

    let hasContent =
        true;

    answers.forEach(
        (answer) => {

            if (
                !answer.value.trim()
            ) {
                hasContent = false;
            }

        }
    );

    if (
        answers.length ===
        0
    ) {
        hasContent = true;
    }

    if (!hasContent) {

        let message =
            card.querySelector(
                ".guided-validation"
            );

        if (!message) {

            message =
                document.createElement(
                    "div"
                );

            message.className =
                "guided-validation";

            const button =
                card.querySelector(
                    ".guided-check"
                );

            card.insertBefore(
                message,
                button
            );
        }

        message.textContent =
            "Please answer all guided questions before completing this section.";

        return;
    }

    guidedState[
        sectionName
    ] = true;

    card.classList.add(
        "completed"
    );

    const button =
        card.querySelector(
            ".guided-check"
        );

    if (button) {

        button.classList.add(
            "checked"
        );

        button.innerHTML = `
            <span>✓</span>
            ${escapeHtml(
                getSectionTitle(
                    sectionName
                )
            )}
            completed
        `;
    }

    const completeIndicator =
        document.getElementById(
            sectionName +
            "Complete"
        );

    if (completeIndicator) {

        completeIndicator.classList.add(
            "visible"
        );
    }

    const validation =
        card.querySelector(
            ".guided-validation"
        );

    if (validation) {
        validation.remove();
    }

    updateGuidedProgress();

    const allComplete =
        guidedState.methodology &&
        guidedState.discussion &&
        guidedState.limitations;

    if (allComplete) {
        unlockQuiz();
    }
}


function updateGuidedProgress() {

    const completed =
        Object.values(
            guidedState
        ).filter(Boolean).length;

    const total =
        3;

    const percentage =
        (completed / total) *
        100;

    const progressFill =
        document.getElementById(
            "guidedProgressFill"
        );

    const progressStatus =
        document.getElementById(
            "guidedProgressStatus"
        );

    if (progressFill) {

        progressFill.style.width =
            percentage + "%";
    }

    if (progressStatus) {

        progressStatus.textContent =
            completed +
            " of " +
            total +
            " sections completed";
    }
}


// ============================================================
// QUIZ
// ============================================================

function resetQuizToLockedState() {

    if (!quizSection) {
        return;
    }

    quizSection.classList.remove(
        "hidden"
    );

    if (quizResult) {

        quizResult.textContent =
            "";

        quizResult.className =
            "quiz-result";
    }

    if (submitQuizButton) {

        submitQuizButton.disabled =
            true;
    }

    if (quizContainer) {

        quizContainer.innerHTML = `
            <div class="quiz-locked">

                <div class="quiz-locked-icon">
                    🔒
                </div>

                <div class="quiz-locked-content">

                    <div class="quiz-locked-label">
                        Comprehension Check
                    </div>

                    <h3>
                        Quiz Locked
                    </h3>

                    <p>
                        Complete the Methodology,
                        Discussion and Limitations
                        sections above to unlock
                        your comprehension quiz.
                    </p>

                    <div class="quiz-requirements">

                        <div>
                            <span>○</span>
                            Methodology
                        </div>

                        <div>
                            <span>○</span>
                            Discussion
                        </div>

                        <div>
                            <span>○</span>
                            Limitations
                        </div>

                    </div>

                </div>

            </div>
        `;
    }
}


async function unlockQuiz() {

    if (!quizSection) {
        return;
    }

    quizSection.classList.remove(
        "hidden"
    );

    if (quizContainer) {

        quizContainer.innerHTML = `
            <div class="quiz-loading">

                <div class="quiz-loading-icon">
                    ✦
                </div>

                <h3>
                    Quiz unlocked
                </h3>

                <p>
                    Preparing your comprehension
                    questions...
                </p>

            </div>
        `;
    }

    try {

        await loadQuiz();

    } catch (error) {

        console.error(
            "Quiz loading error:",
            error
        );

        if (quizContainer) {

            quizContainer.innerHTML = `
                <div class="error-message">
                    Unable to load the quiz.
                    ${escapeHtml(
                        error.message
                    )}
                </div>
            `;
        }
    }
}


async function loadQuiz() {

    const id =
        getCurrentPaperId();

    if (!id) {
        return;
    }

    const data =
        await apiRequest(
            "/quiz/" + id
        );

    currentQuiz =
        data.quiz ||
        data.questions ||
        data;

    renderQuiz();
}


function getQuizQuestions() {

    if (!currentQuiz) {
        return [];
    }

    if (
        Array.isArray(
            currentQuiz
        )
    ) {
        return currentQuiz;
    }

    if (
        Array.isArray(
            currentQuiz.questions
        )
    ) {
        return currentQuiz.questions;
    }

    if (
        Array.isArray(
            currentQuiz.quiz
        )
    ) {
        return currentQuiz.quiz;
    }

    return [];
}


function renderQuiz() {

    if (!quizContainer) {
        return;
    }

    const questions =
        getQuizQuestions();

    if (
        !questions.length
    ) {

        quizContainer.innerHTML = `
            <div class="quiz-empty">
                No quiz questions are
                available for this paper.
            </div>
        `;

        return;
    }

    let html =
        "";

    questions.forEach(
        (
            question,
            index
        ) => {

            const questionText =
                getQuestionText(
                    question
                );

            const options =
                question.options ||
                question.choices ||
                [];

            html += `
                <div
                    class="quiz-question"
                    data-question-index="${index}"
                >

                    <div class="quiz-question-top">

                        <span class="quiz-question-number">
                            ${String(
                                index + 1
                            ).padStart(2, "0")}
                        </span>

                        <span class="quiz-question-label">
                            Question ${index + 1}
                        </span>

                    </div>

                    <h3>
                        ${escapeHtml(
                            questionText
                        )}
                    </h3>

                    <div class="quiz-options">
            `;

            if (
                Array.isArray(
                    options
                )
            ) {

                options.forEach(
                    (
                        option,
                        optionIndex
                    ) => {

                        const optionText =
                            typeof option ===
                            "string"
                                ? option
                                : (
                                    option.text ||
                                    option.label ||
                                    option.answer ||
                                    ""
                                );

                        html += `
                            <label class="quiz-option">

                                <input
                                    type="radio"
                                    name="quiz-question-${index}"
                                    value="${escapeAttribute(
                                        String(
                                            optionIndex
                                        )
                                    )}"
                                >

                                <span class="quiz-option-marker">
                                    ${String.fromCharCode(
                                        65 +
                                        optionIndex
                                    )}
                                </span>

                                <span class="quiz-option-text">
                                    ${escapeHtml(
                                        optionText
                                    )}
                                </span>

                            </label>
                        `;
                    }
                );
            }

            html += `
                    </div>

                </div>
            `;
        }
    );

    quizContainer.innerHTML =
        html;

    if (submitQuizButton) {

        submitQuizButton.disabled =
            false;
    }

    if (quizResult) {

        quizResult.textContent =
            "";

        quizResult.className =
            "quiz-result";
    }
}


// ============================================================
// QUIZ SUBMISSION
// ============================================================

async function submitQuiz() {

    const id =
        getCurrentPaperId();

    if (!id) {

        if (quizResult) {

            quizResult.textContent =
                "No paper is currently selected.";

            quizResult.className =
                "quiz-result error-message";
        }

        return;
    }

    const questions =
        getQuizQuestions();

    if (!questions.length) {

        if (quizResult) {

            quizResult.textContent =
                "No quiz questions are available.";

            quizResult.className =
                "quiz-result error-message";
        }

        return;
    }

    /*
     * IMPORTANT:
     *
     * The Flask backend expects:
     *
     * {
     *     "answers": {
     *         "1": "1",
     *         "2": "1",
     *         "3": "0",
     *         "4": "2",
     *         "5": "0"
     *     }
     * }
     *
     * NOT:
     *
     * [
     *     "1",
     *     "1",
     *     "0",
     *     "2",
     *     "0"
     * ]
     */

    const answers = {};

    for (
        let index = 0;
        index < questions.length;
        index++
    ) {

        const selected =
            document.querySelector(
                'input[name="quiz-question-' +
                index +
                '"]:checked'
            );

        if (!selected) {

            if (quizResult) {

                quizResult.textContent =
                    "Please answer every quiz question before submitting.";

                quizResult.className =
                    "quiz-result error-message";
            }

            return;
        }

        const questionId =
            String(
                questions[index].id
            );

        answers[
            questionId
        ] =
            selected.value;
    }

    if (
        Object.keys(answers).length !==
        questions.length
    ) {

        if (quizResult) {

            quizResult.textContent =
                "Please answer every quiz question before submitting.";

            quizResult.className =
                "quiz-result error-message";
        }

        return;
    }

    if (submitQuizButton) {

        submitQuizButton.disabled =
            true;

        submitQuizButton.textContent =
            "Checking answers...";
    }

    try {

        const data =
            await apiRequest(
                "/quiz/" +
                id +
                "/submit",
                {
                    method: "POST",

                    body: {
                        answers:
                            answers,

                        session_id:
                            currentSessionId
                    }
                }
            );

        const score =
            data.score;

        const totalQuestions =
            data.total_questions ||
            questions.length;

        const percentage =
            data.percentage;

        const answeredCount =
            Object.keys(answers).length;

        if (quizResult) {

    let resultText =
        "Quiz submitted successfully.";

    if (
        score !== undefined &&
        score !== null
    ) {

        resultText =
            "You scored " +
            score +
            " / " +
            totalQuestions;

        if (
            percentage !==
            undefined &&
            percentage !== null
        ) {

            resultText +=
                " (" +
                percentage +
                "%)";
        }

        resultText +=
            " — Questions answered: " +
            answeredCount +
            " / " +
            totalQuestions;
    }

    quizResult.textContent =
        resultText;

    quizResult.className =
        "quiz-result quiz-score";
}

        if (submitQuizButton) {

            submitQuizButton.disabled =
                true;

            submitQuizButton.textContent =
                "Quiz Submitted";
        }

        showCompletion();

    } catch (error) {

        console.error(
            "Quiz submission error:",
            error
        );

        if (quizResult) {

            quizResult.textContent =
                "Unable to submit quiz: " +
                error.message;

            quizResult.className =
                "quiz-result error-message";
        }

        if (submitQuizButton) {

            submitQuizButton.disabled =
                false;

            submitQuizButton.textContent =
                "Submit Quiz";
        }
    }
}


// ============================================================
// COMPLETION
// ============================================================

function showCompletion() {

    if (completionSection) {

        completionSection.classList.remove(
            "hidden"
        );
    }

    if (completionSection) {

        completionSection.scrollIntoView({
            behavior: "smooth",
            block: "center"
        });
    }
}


async function finishReading() {

    if (!currentSessionId) {

        showDashboard();

        return;
    }

    if (finishReadingButton) {

        finishReadingButton.disabled =
            true;

        finishReadingButton.textContent =
            "Finishing...";
    }

    try {

        await apiRequest(
            "/session/complete/" +
            currentSessionId,
            {
                method: "POST"
            }
        );

        currentPaperId =
            null;

        currentSessionId =
            null;

        guidedReadingData =
            null;

        guidedState = {
            methodology: false,
            discussion: false,
            limitations: false
        };

        currentQuiz =
            null;

        showDashboard();

    } catch (error) {

        console.error(
            "Finish reading error:",
            error
        );

        if (quizResult) {

            quizResult.textContent =
                "Unable to finish reading session: " +
                error.message;

            quizResult.className =
                "quiz-result error-message";
        }

    } finally {

        if (finishReadingButton) {

            finishReadingButton.disabled =
                false;

            finishReadingButton.textContent =
                "Finish Reading";
        }
    }
}


// ============================================================
// HISTORY
// ============================================================

async function showHistory() {

    showOnlySection(
        historySection
    );

    updatePageTitle(
        "Reading History"
    );

    setActiveNavigation(
        "historySection"
    );

    if (guidedSection) {
        guidedSection.classList.add(
            "hidden"
        );
    }

    if (questionSection) {
        questionSection.classList.add(
            "hidden"
        );
    }

    if (quizSection) {
        quizSection.classList.add(
            "hidden"
        );
    }

    if (completionSection) {
        completionSection.classList.add(
            "hidden"
        );
    }

    await loadHistory();
}


async function loadHistory() {

    if (!historyOutput) {
        return;
    }

    historyOutput.innerHTML = `
        <div class="history-loading">
            Loading your reading history...
        </div>
    `;

    try {

        const data = await apiRequest("/history");

        const history =
            data.history ||
            data.papers ||
            data ||
            [];

        if (
            !Array.isArray(history) ||
            history.length === 0
        ) {

            historyOutput.innerHTML = `
                <div class="empty-reading">

                    <h3>No reading history yet</h3>

                    <p>
                        Upload your first academic paper
                        to start building your reading history.
                    </p>

                </div>
            `;

            return;
        }

        let html = "";

        history.forEach((item) => {

            const filename =
                item.filename ||
                item.title ||
                "Untitled paper";

            const date =
                item.started_at ||
                item.created_at ||
                item.uploaded_at ||
                item.date ||
                "";

            const hasQuizResult =
                item.score !== null &&
                item.score !== undefined &&
                item.total_questions !== null &&
                item.total_questions !== undefined &&
                Number(item.total_questions) > 0;

            let quizInformation = "";

            if (hasQuizResult) {

                const score =
                    Number(item.score);

                const total =
                    Number(item.total_questions);

                const percentage =
                    Math.round((score / total) * 100);

                quizInformation = `
                    <div class="history-quiz-result">

                        <p>
                            <strong>Quiz Score:</strong>
                            ${score} / ${total}
                        </p>

                        <p>
                            <strong>Percentage:</strong>
                            ${percentage}%
                        </p>

                        <p>
                            <strong>Status:</strong>
                            Quiz completed
                        </p>

                    </div>
                `;

            } else {

                quizInformation = `
                    <div class="history-quiz-result">

                        <p>
                            <strong>Quiz Result:</strong>
                            Not completed yet
                        </p>

                    </div>
                `;
            }

            html += `
                <div class="history-item">

                    <div class="history-item-main">

                        <h3>
                            ${escapeHtml(filename)}
                        </h3>

                        ${
                            date
                                ? `
                                    <p>
                                        <strong>Reading Date:</strong>
                                        ${escapeHtml(date)}
                                    </p>
                                `
                                : ""
                        }

                        ${quizInformation}

                    </div>

                </div>
            `;
        });

        historyOutput.innerHTML = html;

    } catch (error) {

        console.error(
            "History error:",
            error
        );

        historyOutput.innerHTML = `
            <div class="error-message">

                Unable to load history.

                ${escapeHtml(error.message)}

            </div>
        `;
    }
}
// ============================================================
// USER / AUTHENTICATION
// ============================================================

async function loadUser() {

    try {

        const data =
            await apiRequest(
                "/me"
            );

        loggedInUser =
            data.user ||
            data;

        const user =
            loggedInUser ||
            {};

        const username =
            user.username ||
            user.name ||
            user.email ||
            "Student";

        if (sidebarUsername) {

            sidebarUsername.textContent =
                username;
        }

        if (sidebarAvatar) {

            const firstLetter =
                username
                    .charAt(0)
                    .toUpperCase();

            sidebarAvatar.textContent =
                firstLetter;
        }

    } catch (error) {

        console.error(
            "Unable to load user:",
            error
        );
    }
}


async function logout() {

    if (logoutButton) {

        logoutButton.disabled =
            true;

        logoutButton.textContent =
            "Logging out...";
    }

    try {

        await apiRequest(
            "/logout",
            {
                method: "POST"
            }
        );

    } catch (error) {

        console.error(
            "Logout error:",
            error
        );
    }

    window.location.href =
        "login.html";
}


// ============================================================
// NAVIGATION EVENTS
// ============================================================

document
    .querySelectorAll(".nav-button")
    .forEach(
        (button) => {

            button.addEventListener(
                "click",
                () => {

                    const section =
                        button.dataset.section;

                    if (
                        section ===
                        "dashboardSection"
                    ) {
                        showDashboard();
                    }

                    if (
                        section ===
                        "uploadSection"
                    ) {
                        showUpload();
                    }

                    if (
                        section ===
                        "historySection"
                    ) {
                        showHistory();
                    }

                }
            );

        }
    );



    if (startReadingButton) {

    startReadingButton.addEventListener(
        "click",
        showUpload
    );
}


if (dashboardHistoryButton) {

    dashboardHistoryButton.addEventListener(
        "click",
        showHistory
    );
}


if (uploadButton) {

    uploadButton.addEventListener(
        "click",
        uploadPaper
    );
}


if (summaryButton) {

    summaryButton.addEventListener(
        "click",
        loadSummary
    );
}


async function askQuestion() {
    const id = getCurrentPaperId();

    if (!id) {
        return;
    }

    const question =
        paperQuestion && paperQuestion.value
            ? paperQuestion.value.trim()
            : "";

    if (!question) {
        if (questionResult) {
            questionResult.textContent =
                "Please enter a question first.";
        }
        return;
    }

    if (questionResult) {
        questionResult.textContent =
            "Thinking about your question...";
    }

    if (askQuestionButton) {
        askQuestionButton.disabled = true;
        askQuestionButton.textContent = "Asking...";
    }

    try {
        const data = await apiRequest("/ask/" + id, {
            method: "POST",
            body: { question: question }
        });

        const answer =
            data.answer ||
            data.response ||
            data.result ||
            "No answer was returned.";

        if (questionResult) {
            questionResult.textContent = answer;
        }
    } catch (error) {
        console.error("Question error:", error);

        if (questionResult) {
            questionResult.textContent =
                "Unable to answer: " + error.message;
        }
    } finally {
        if (askQuestionButton) {
            askQuestionButton.disabled = false;
            askQuestionButton.textContent = "Ask Question";
        }
    }
}
if (askQuestionButton) {

    askQuestionButton.addEventListener(
        "click",
        askQuestion
    );
}


if (submitQuizButton) {

    submitQuizButton.addEventListener(
        "click",
        submitQuiz
    );
}


if (finishReadingButton) {

    finishReadingButton.addEventListener(
        "click",
        finishReading
    );
}


if (logoutButton) {

    logoutButton.addEventListener(
        "click",
        logout
    );
}


// ============================================================
// SMALL UTILITY FUNCTIONS
// ============================================================

function escapeHtml(value) {

    if (
        value === null ||
        value === undefined
    ) {
        return "";
    }

    return String(value)
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );
}


function escapeAttribute(value) {

    return escapeHtml(value);
}


function formatText(value) {

    if (
        value === null ||
        value === undefined
    ) {
        return "";
    }

    return escapeHtml(value)
        .replace(
            /\n\n/g,
            "</p><p>"
        )
        .replace(
            /\n/g,
            "<br>"
        );
}


// ============================================================
// INITIALISE
// ============================================================

async function initialiseDashboard() {

    await loadUser();

    showDashboard();
}


document.addEventListener(
    "DOMContentLoaded",
    initialiseDashboard
);