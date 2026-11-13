// ============================================================
// READLYAI AUTHENTICATION JAVASCRIPT
// ============================================================

// Use the same server that is serving the frontend.
const API_URL = window.location.origin;


// ============================================================
// API HELPER
// ============================================================

async function apiRequest(url, options = {}) {

    const response = await fetch(
        `${API_URL}${url}`,
        {
            ...options,

            credentials: "include",

            headers: {
                "Content-Type": "application/json",
                ...(options.headers || {})
            }
        }
    );


    let data;

    try {

        data = await response.json();

    } catch (error) {

        throw new Error(
            "The server returned an invalid response."
        );
    }


    if (!response.ok) {

        throw new Error(
            data.error ||
            "Something went wrong."
        );
    }


    return data;
}


// ============================================================
// LOGIN
// ============================================================

const loginForm =
    document.getElementById("loginForm");


if (loginForm) {

    loginForm.addEventListener(
        "submit",
        async function (event) {

            event.preventDefault();


            const usernameInput =
                document.getElementById(
                    "loginUsername"
                );

            const passwordInput =
                document.getElementById(
                    "loginPassword"
                );

            const message =
                document.getElementById(
                    "loginStatus"
                );

            const button =
                document.getElementById(
                    "loginButton"
                );


            const username =
                usernameInput.value.trim();

            const password =
                passwordInput.value;


            if (!username || !password) {

                message.textContent =
                    "Please enter your username and password.";

                return;
            }


            message.textContent =
                "Logging in...";

            button.disabled = true;


            try {

                const data =
                    await apiRequest(
                        "/login",
                        {
                            method: "POST",

                            body: JSON.stringify({
                                username: username,
                                password: password,
                                remember: document.getElementById("rememberMe")?.checked || false
                            })
                        }
                    );


                message.textContent =
                    data.message ||
                    "Login successful.";


                setTimeout(
                    function () {

                        window.location.href =
                            "app.html";

                    },
                    300
                );


            } catch (error) {

                console.error(
                    "Login error:",
                    error
                );

                message.textContent =
                    error.message;

                button.disabled = false;
            }

        }
    );
}


// ============================================================
// REGISTER
// ============================================================

const registerForm =
    document.getElementById(
        "registerForm"
    );


if (registerForm) {

    registerForm.addEventListener(
        "submit",
        async function (event) {

            event.preventDefault();


            const usernameInput =
                document.getElementById(
                    "registerUsername"
                );

            const passwordInput =
                document.getElementById(
                    "registerPassword"
                );

            const confirmPasswordInput =
                document.getElementById(
                    "confirmPassword"
                );

            const message =
                document.getElementById(
                    "registerStatus"
                );

            const button =
                document.getElementById(
                    "registerButton"
                );


            const username =
                usernameInput.value.trim();

            const password =
                passwordInput.value;

            const confirmPassword =
                confirmPasswordInput.value;


            if (
                !username ||
                !password ||
                !confirmPassword
            ) {

                message.textContent =
                    "Please fill in all fields.";

                return;
            }


            if (
                password !==
                confirmPassword
            ) {

                message.textContent =
                    "Passwords do not match.";

                return;
            }


            if (password.length < 4) {

                message.textContent =
                    "Password must be at least 4 characters.";

                return;
            }


            message.textContent =
                "Creating account...";

            button.disabled = true;


            try {

                const data =
                    await apiRequest(
                        "/register",
                        {
                            method: "POST",

                            body: JSON.stringify({
                                username: username,
                                password: password
                            })
                        }
                    );


                message.textContent =
                    data.message ||
                    "Account created successfully.";


                setTimeout(
                    function () {

                        window.location.href =
                            "login.html";

                    },
                    1000
                );


            } catch (error) {

                console.error(
                    "Registration error:",
                    error
                );

                message.textContent =
                    error.message;

                button.disabled = false;
            }

        }
    );
}