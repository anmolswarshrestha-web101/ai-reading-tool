const API_URL = "";

// ============================================================
// GLOBAL VARIABLES
// ============================================================

let currentPaperId = null;
let currentSessionId = null;
let currentQuiz = [];


// ============================================================
// API HELPER
// ============================================================

async function apiRequest(endpoint, options = {}) {

    const response = await fetch(
        `${API_URL}${endpoint}`,
        {
            ...options,

            credentials: "include",

            headers: {
                ...(options.body instanceof FormData
                    ? {}
                    : {
                        "Content-Type": "application/json"
                    }),

                ...(options.headers || {})
            }
        }
    );

    let data = {};

    try {
        data = await response.json();
    } catch {
        data = {};
    }

    if (!response.ok) {
        throw new Error(
            data.error ||
            `Request failed (${response.status})`
        );
    }

    return data;
}


// ============================================================
// GET HTML ELEMENTS
// ============================================================

const dashboardSection =
    document.getElementById("dashboardSection");

const uploadSection =
    document.getElementById("uploadSection");

const readingSection =
    document.getElementById("readingSection");

const historySection =
    document.getElementById("historySection");

const pageTitle =
    document.getElementById("pageTitle");

const loggedInUser =
    document.getElementById("loggedInUser");

const sidebarUsername =
    document.getElementById("sidebarUsername");

const sidebarAvatar =
    document.getElementById("sidebarAvatar");

const logoutButton =
    document.getElementById("logoutButton");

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

const guidedSection =
    document.getElementById("guidedSection");

const guidedContent =
    document.getElementById("guidedContent");

const quizSection =
    document.getElementById("quizSection");

const quizContainer =
    document.getElementById("quizContainer");

const submitQuizButton =
    document.getElementById("submitQuizButton");

const quizResult =
    document.getElementById("quizResult");

const completionSection =
    document.getElementById("completionSection");

const finishReadingButton =
    document.getElementById("finishReadingButton");

const historyOutput =
    document.getElementById("historyOutput");

const dashboardRecent =
    document.getElementById("dashboardRecent");


// ============================================================
// HTML ESCAPING
// ============================================================

function escapeHtml(value) {

    const div =
        document.createElement("div");

    div.textContent =
        value ?? "";

    return div.innerHTML;
}


// ============================================================
// PAGE SECTION CONTROL
// ============================================================

function hideAllSections() {

    const sections = [
        dashboardSection,
        uploadSection,
        readingSection,
        historySection
    ];

    sections.forEach(section => {

        if (section) {
            section.classList.add("hidden");
        }

    });
}


function showSection(section) {

    hideAllSections();

    if (section) {
        section.classList.remove("hidden");
    }
}


// ============================================================
// NAVIGATION ACTIVE STATE
// ============================================================

function updateActiveNav(sectionId) {

    const buttons =
        document.querySelectorAll(".nav-button");

    buttons.forEach(button => {

        if (
            button.dataset.section ===
            sectionId
        ) {

            button.classList.add("active");

        } else {

            button.classList.remove("active");

        }

    });
}


// ============================================================
// LOAD CURRENT USER
// ============================================================

async function loadUser() {

    try {

        const data =
            await apiRequest("/me");

        if (
            !data.user ||
            !data.user.username
        ) {

            throw new Error(
                "User information was not returned."
            );
        }

        const username =
            data.user.username;

        if (loggedInUser) {
            loggedInUser.textContent =
                username;
        }

        if (sidebarUsername) {
            sidebarUsername.textContent =
                username;
        }

        if (sidebarAvatar) {

            sidebarAvatar.textContent =
                username
                    .charAt(0)
                    .toUpperCase();
        }

        return true;

    } catch (error) {

        console.error(
            "Authentication error:",
            error
        );

        window.location.href =
            "login.html";

        return false;
    }
}


// ============================================================
// DASHBOARD
// ============================================================

function showDashboard() {

    showSection(
        dashboardSection
    );

    updateActiveNav(
        "dashboardSection"
    );

    if (pageTitle) {

        pageTitle.textContent =
            "Dashboard";
    }

    loadDashboardHistory();
}


async function loadDashboardHistory() {

    if (!dashboardRecent) {
        return;
    }

    dashboardRecent.innerHTML =
        "<p>Loading...</p>";

    try {

        const data =
            await apiRequest("/history");

        const history =
            data.history || [];

        if (history.length === 0) {

            dashboardRecent.innerHTML =
                `
                    <div class="empty-state">
                        No reading activity yet.
                    </div>
                `;

            return;
        }

        const recent =
            history.slice(0, 3);

        dashboardRecent.innerHTML =
            recent.map(item => {

                const score =
                    item.score !== null &&
                    item.score !== undefined

                        ? `${item.score}/${item.total_questions}`

                        : "Not completed";

                return `
                    <div class="history-item">

                        <h3>
                            ${escapeHtml(item.filename)}
                        </h3>

                        <p>
                            Quiz Score:
                            <strong>
                                ${escapeHtml(score)}
                            </strong>
                        </p>

                    </div>
                `;

            }).join("");

    } catch (error) {

        console.error(
            "Dashboard history error:",
            error
        );

        dashboardRecent.innerHTML =
            `
                <div class="error-state">
                    Could not load reading history.
                </div>
            `;
    }
}


// ============================================================
// UPLOAD PAGE
// ============================================================

function showUpload() {

    showSection(
        uploadSection
    );

    updateActiveNav(
        "uploadSection"
    );

    if (pageTitle) {

        pageTitle.textContent =
            "Upload Paper";
    }
}


// ============================================================
// HISTORY PAGE
// ============================================================

async function showHistory() {

    showSection(
        historySection
    );

    updateActiveNav(
        "historySection"
    );

    if (pageTitle) {

        pageTitle.textContent =
            "Reading History";
    }

    await loadHistory();
}


// ============================================================
// SIDEBAR NAVIGATION
// ============================================================

document
    .querySelectorAll(".nav-button")
    .forEach(button => {

        button.addEventListener(
            "click",
            async () => {

                const section =
                    button.dataset.section;

                if (
                    section ===
                    "dashboardSection"
                ) {

                    showDashboard();

                } else if (
                    section ===
                    "uploadSection"
                ) {

                    showUpload();

                } else if (
                    section ===
                    "historySection"
                ) {

                    await showHistory();
                }
            }
        );

    });


// ============================================================
// DASHBOARD BUTTONS
// ============================================================

if (startReadingButton) {

    startReadingButton.addEventListener(
        "click",
        () => {

            showUpload();

        }
    );
}


if (dashboardHistoryButton) {

    dashboardHistoryButton.addEventListener(
        "click",
        () => {

            showHistory();

        }
    );
}


// ============================================================
// FILE SELECTION
// ============================================================

if (pdfFile) {

    pdfFile.addEventListener(
        "change",
        () => {

            if (
                !pdfFile.files ||
                pdfFile.files.length === 0
            ) {

                if (selectedFile) {

                    selectedFile.textContent =
                        "No file selected.";
                }

                return;
            }

            const file =
                pdfFile.files[0];

            if (selectedFile) {

                selectedFile.textContent =
                    `Selected: ${file.name}`;
            }
        }
    );
}


// ============================================================
// UPLOAD PAPER
// ============================================================

if (uploadButton) {

    uploadButton.addEventListener(
        "click",
        async () => {

            if (
                !pdfFile ||
                !pdfFile.files ||
                pdfFile.files.length === 0
            ) {

                if (uploadStatus) {

                    uploadStatus.textContent =
                        "Please select a PDF or TXT file first.";
                }

                return;
            }

            const file =
                pdfFile.files[0];

            const extension =
                file.name
                    .split(".")
                    .pop()
                    .toLowerCase();

            if (
                extension !== "pdf" &&
                extension !== "txt"
            ) {

                if (uploadStatus) {

                    uploadStatus.textContent =
                        "Only PDF and TXT files are supported.";
                }

                return;
            }

            if (uploadStatus) {

                uploadStatus.textContent =
                    "Uploading file...";
            }

            uploadButton.disabled =
                true;

            const formData =
                new FormData();

            formData.append(
                "file",
                file
            );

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
                    data.paper_id;

                if (paperId) {

                    paperId.textContent =
                        currentPaperId;
                }

                if (paperFilename) {

                    paperFilename.textContent =
                        data.filename;
                }

                if (uploadStatus) {

                    uploadStatus.textContent =
                        "Upload successful. Starting reading session...";
                }

                await startReadingSession();

            } catch (error) {

                console.error(
                    "Upload error:",
                    error
                );

                if (uploadStatus) {

                    uploadStatus.textContent =
                        `Error: ${error.message}`;
                }

            } finally {

                uploadButton.disabled =
                    false;
            }
        }
    );
}


// ============================================================
// START READING SESSION
// ============================================================

async function startReadingSession() {

    if (!currentPaperId) {
        return;
    }

    try {

        const data =
            await apiRequest(
                `/session/start/${currentPaperId}`,
                {
                    method: "POST"
                }
            );

        currentSessionId =
            data.session_id;

        if (sessionId) {

            sessionId.textContent =
                currentSessionId;
        }

        showReading();

    } catch (error) {

        console.error(
            "Reading session error:",
            error
        );

        if (uploadStatus) {

            uploadStatus.textContent =
                `Error: ${error.message}`;
        }
    }
}


// ============================================================
// SHOW READING WORKSPACE
// ============================================================

function showReading() {

    showSection(
        readingSection
    );

    updateActiveNav(null);

    if (pageTitle) {

        pageTitle.textContent =
            "Reading Workspace";
    }

    if (summaryOutput) {

        summaryOutput.innerHTML =
            "<p>Click Generate Summary to begin.</p>";
    }

    if (guidedSection) {

        guidedSection.classList.add(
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

    if (quizResult) {

        quizResult.innerHTML =
            "";
    }

    if (guidedContent) {

        guidedContent.innerHTML =
            `
                <div class="guided-item">

                    <h3>
                        <span class="guided-number">1</span>
                        Main Idea
                    </h3>

                    <p>
                        Generate the summary first.
                        The main idea of your paper will
                        appear here.
                    </p>

                </div>

                <div class="guided-item">

                    <h3>
                        <span class="guided-number">2</span>
                        Key Concepts
                    </h3>

                    <p>
                        Important concepts from the paper
                        will be displayed here.
                    </p>

                </div>

                <div class="guided-item">

                    <h3>
                        <span class="guided-number">3</span>
                        What to Remember
                    </h3>

                    <p>
                        Review the central message of the
                        paper before starting the quiz.
                    </p>

                </div>
            `;
    }

    if (quizContainer) {

        quizContainer.innerHTML =
            "Loading quiz...";
    }

    currentQuiz = [];
}


// ============================================================
// CREATE GUIDED READING
// ============================================================

function createGuidedReading(summaryText) {

    if (!guidedContent) {
        return;
    }

    const cleanText =
        String(summaryText || "")
            .trim();

    if (!cleanText) {

        guidedContent.innerHTML =
            `
                <div class="guided-item">

                    <h3>
                        <span class="guided-number">1</span>
                        Main Idea
                    </h3>

                    <p>
                        No summary information was returned.
                    </p>

                </div>
            `;

        return;
    }

    const sentences =
        cleanText
            .replace(/\n+/g, " ")
            .split(/(?<=[.!?])\s+/)
            .map(sentence => sentence.trim())
            .filter(sentence => sentence.length > 0);

    const mainIdea =
        sentences.slice(0, 2).join(" ");

    const keyConcepts =
        sentences.slice(
            2,
            Math.min(5, sentences.length)
        ).join(" ");

    const takeaway =
        sentences.length > 5
            ? sentences.slice(5, 8).join(" ")
            : sentences.slice(2).join(" ");

    guidedContent.innerHTML =
        `
            <div class="guided-item">

                <h3>
                    <span class="guided-number">1</span>
                    Main Idea
                </h3>

                <p>
                    ${escapeHtml(
                        mainIdea ||
                        "Review the generated summary to identify the main idea."
                    )}
                </p>

            </div>


            <div class="guided-item">

                <h3>
                    <span class="guided-number">2</span>
                    Key Concepts
                </h3>

                <p>
                    ${escapeHtml(
                        keyConcepts ||
                        "Focus on the important concepts presented in the summary."
                    )}
                </p>

            </div>


            <div class="guided-item">

                <h3>
                    <span class="guided-number">3</span>
                    What to Remember
                </h3>

                <p>
                    ${escapeHtml(
                        takeaway ||
                        "Review the central message before attempting the quiz."
                    )}
                </p>

            </div>
        `;
}


// ============================================================
// GENERATE SUMMARY
// ============================================================

if (summaryButton) {

    summaryButton.addEventListener(
        "click",
        async () => {

            if (!currentPaperId) {

                if (summaryOutput) {

                    summaryOutput.innerHTML =
                        "<p>No paper is currently loaded.</p>";
                }

                return;
            }

            summaryButton.disabled =
                true;

            summaryButton.textContent =
                "Generating...";

            if (summaryOutput) {

                summaryOutput.innerHTML =
                    "<p>Generating your academic summary...</p>";
            }

            try {

                const data =
                    await apiRequest(
                        `/summarize/${currentPaperId}`,
                        {
                            method: "POST"
                        }
                    );

                if (summaryOutput) {

                    summaryOutput.innerHTML =
                        formatSummary(
                            data.summary
                        );
                }


                // SHOW AND POPULATE GUIDED READING

                createGuidedReading(
                    data.summary
                );

                if (guidedSection) {

                    guidedSection.classList.remove(
                        "hidden"
                    );
                }


                // LOAD QUIZ

                await loadQuiz();

            } catch (error) {

                console.error(
                    "Summary error:",
                    error
                );

                if (summaryOutput) {

                    summaryOutput.innerHTML =
                        `
                            <div class="error-state">
                                Error:
                                ${escapeHtml(error.message)}
                            </div>
                        `;
                }

            } finally {

                summaryButton.disabled =
                    false;

                summaryButton.textContent =
                    "Generate Summary";
            }
        }
    );
}


// ============================================================
// FORMAT SUMMARY
// ============================================================

function formatSummary(text) {

    if (!text) {

        return `
            <p>
                No summary was generated.
            </p>
        `;
    }

    return escapeHtml(text)
        .replace(/\n\n/g, "<br><br>")
        .replace(/\n/g, "<br>");
}


// ============================================================
// LOAD QUIZ
// ============================================================

async function loadQuiz() {

    if (!currentPaperId) {
        return false;
    }

    try {

        if (quizContainer) {

            quizContainer.innerHTML =
                "<p>Loading quiz questions...</p>";
        }

        const data =
            await apiRequest(
                `/quiz/${currentPaperId}`
            );

        currentQuiz =
            data.questions || [];

        renderQuiz();

        if (quizSection) {

            quizSection.classList.remove(
                "hidden"
            );
        }

        return true;

    } catch (error) {

        console.error(
            "Quiz loading error:",
            error
        );

        if (quizContainer) {

            quizContainer.innerHTML =
                `
                    <div class="error-state">
                        Error loading quiz:
                        ${escapeHtml(error.message)}
                    </div>
                `;
        }

        return false;
    }
}


// ============================================================
// RENDER QUIZ
// ============================================================

function renderQuiz() {

    if (!quizContainer) {
        return;
    }

    if (currentQuiz.length === 0) {

        quizContainer.innerHTML =
            `
                <div class="empty-state">
                    No quiz questions available.
                </div>
            `;

        return;
    }

    quizContainer.innerHTML =
        currentQuiz.map(
            (question, index) => {

                const options =
                    Array.isArray(
                        question.options
                    )
                        ? question.options
                        : [];

                return `
                    <div class="question-box">

                        <h3>
                            ${index + 1}.
                            ${escapeHtml(
                                question.question
                            )}
                        </h3>

                        <div class="quiz-options">

                            ${options.map(
                                (option, optionIndex) => {

                                    return `
                                        <label>

                                            <input
                                                type="radio"
                                                name="question-${question.id}"
                                                value="${optionIndex}"
                                            >

                                            ${escapeHtml(
                                                option
                                            )}

                                        </label>
                                    `;
                                }
                            ).join("")}

                        </div>

                    </div>
                `;
            }
        ).join("");
}


// ============================================================
// SUBMIT QUIZ
// ============================================================

if (submitQuizButton) {

    submitQuizButton.addEventListener(
        "click",
        async () => {

            if (!currentPaperId) {

                if (quizResult) {

                    quizResult.innerHTML =
                        "<p>No paper is currently loaded.</p>";
                }

                return;
            }


            if (currentQuiz.length === 0) {

                const loaded =
                    await loadQuiz();

                if (!loaded) {
                    return;
                }
            }


            const answers = {};
            let unanswered = 0;


            currentQuiz.forEach(
                question => {

                    const selected =
                        document.querySelector(
                            `input[name="question-${question.id}"]:checked`
                        );


                    if (selected) {

                        answers[
                            String(question.id)
                        ] =
                            Number(
                                selected.value
                            );

                    } else {

                        unanswered++;
                    }

                }
            );


            if (unanswered > 0) {

                if (quizResult) {

                    quizResult.innerHTML =
                        `
                            <p>
                                Please answer all
                                ${currentQuiz.length}
                                questions before submitting.
                            </p>
                        `;
                }

                return;
            }


            submitQuizButton.disabled =
                true;

            submitQuizButton.textContent =
                "Submitting...";


            try {

                const data =
                    await apiRequest(
                        `/quiz/${currentPaperId}/submit`,
                        {
                            method: "POST",

                            body: JSON.stringify({
                                answers: answers,

                                session_id:
                                    currentSessionId
                            })
                        }
                    );


                // ====================================================
                // PERCENTAGE CALCULATION
                // ====================================================

                const score =
                    Number(data.score) || 0;

                const totalQuestions =
                    Number(data.total_questions) ||
                    currentQuiz.length ||
                    1;

                const percentage =
                    Math.round(
                        (score / totalQuestions) * 100
                    );


                if (quizResult) {

                    quizResult.innerHTML =
                        `
                            <div class="card">

                                <div class="eyebrow">
                                    Quiz completed
                                </div>

                                <div class="card-title">
                                    Your Result
                                </div>

                                <div class="quiz-percentage">
                                    ${percentage}%
                                </div>

                                <div class="quiz-score-detail">
                                    ${score}
                                    correct out of
                                    ${totalQuestions}
                                    questions.
                                </div>

                            </div>
                        `;
                }


                if (completionSection) {

                    completionSection.classList.remove(
                        "hidden"
                    );
                }

            } catch (error) {

                console.error(
                    "Quiz submission error:",
                    error
                );

                if (quizResult) {

                    quizResult.innerHTML =
                        `
                            <div class="error-state">
                                Error:
                                ${escapeHtml(
                                    error.message
                                )}
                            </div>
                        `;
                }

            } finally {

                submitQuizButton.disabled =
                    false;

                submitQuizButton.textContent =
                    "Submit Quiz";
            }

        }
    );
}


// ============================================================
// FINISH READING
// ============================================================

if (finishReadingButton) {

    finishReadingButton.addEventListener(
        "click",
        async () => {

            if (!currentSessionId) {

                showDashboard();

                return;
            }


            finishReadingButton.disabled =
                true;

            finishReadingButton.textContent =
                "Saving...";


            try {

                await apiRequest(
                    `/session/complete/${currentSessionId}`,
                    {
                        method: "POST"
                    }
                );


                currentPaperId = null;
                currentSessionId = null;
                currentQuiz = [];


                showDashboard();

            } catch (error) {

                console.error(
                    "Completion error:",
                    error
                );

                if (quizResult) {

                    quizResult.innerHTML =
                        `
                            <div class="error-state">
                                Could not complete the session:
                                ${escapeHtml(
                                    error.message
                                )}
                            </div>
                        `;
                }

            } finally {

                finishReadingButton.disabled =
                    false;

                finishReadingButton.textContent =
                    "Return to Dashboard";
            }
        }
    );
}


// ============================================================
// READING HISTORY
// ============================================================

async function loadHistory() {

    if (!historyOutput) {
        return;
    }

    historyOutput.innerHTML =
        `
            <div class="card">
                <p>Loading history...</p>
            </div>
        `;


    try {

        const data =
            await apiRequest(
                "/history"
            );

        const history =
            data.history || [];


        if (history.length === 0) {

            historyOutput.innerHTML =
                `
                    <div class="card">

                        <div class="empty-state">
                            No reading history yet.
                        </div>

                    </div>
                `;

            return;
        }


        historyOutput.innerHTML =
            history.map(
                item => {

                    const score =
                        item.score !== null &&
                        item.score !== undefined

                            ? `${item.score}/${item.total_questions}`

                            : "Not completed";


                    const status =
                        item.completed_at
                            ? "Completed"
                            : "In progress";


                    return `
                        <div class="history-item">

                            <h3>
                                ${escapeHtml(
                                    item.filename
                                )}
                            </h3>

                            <p>
                                Status:
                                <strong>
                                    ${escapeHtml(status)}
                                </strong>
                            </p>

                            <p>
                                Quiz Score:
                                <strong>
                                    ${escapeHtml(score)}
                                </strong>
                            </p>

                            <p>
                                Started:
                                <strong>
                                    ${escapeHtml(
                                        item.started_at
                                    )}
                                </strong>
                            </p>

                        </div>
                    `;
                }
            ).join("");


    } catch (error) {

        console.error(
            "History error:",
            error
        );

        historyOutput.innerHTML =
            `
                <div class="card">

                    <div class="error-state">

                        Error loading history:

                        ${escapeHtml(
                            error.message
                        )}

                    </div>

                </div>
            `;
    }
}


// ============================================================
// LOGOUT
// ============================================================

if (logoutButton) {

    logoutButton.addEventListener(
        "click",
        async () => {

            logoutButton.disabled =
                true;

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

            } finally {

                window.location.href =
                    "index.html";
            }
        }
    );
}


// ============================================================
// INITIALISE APPLICATION
// ============================================================

async function initialiseDashboard() {

    const authenticated =
        await loadUser();

    if (!authenticated) {
        return;
    }

    showDashboard();
}


initialiseDashboard();