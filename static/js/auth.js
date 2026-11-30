function showMessage(text, type) {
    const box = document.getElementById("message");
    box.textContent = text;
    box.className = "message " + type;
}

async function postJson(url, data) {
    const response = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
    });
    const result = await response.json();
    return { ok: response.ok, result: result };
}

const loginForm = document.getElementById("login-form");
if (loginForm) {
    loginForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const button = loginForm.querySelector("button");
        button.disabled = true;
        button.textContent = "Logging in...";

        const { ok, result } = await postJson("/login", {
            username: document.getElementById("username").value,
            password: document.getElementById("password").value,
        });

        button.disabled = false;
        button.textContent = "Log In";

        if (ok) {
            showMessage("Welcome, " + result.username + "! Opening the scanner...", "success");
            setTimeout(() => { window.location.href = "/scanner"; }, 1500);
        } else {
            showMessage(result.error, "error");
        }
    });
}

const registerForm = document.getElementById("register-form");
if (registerForm) {
    registerForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const password = document.getElementById("password").value;
        const confirm = document.getElementById("confirm").value;

        if (password !== confirm) {
            showMessage("The two passwords do not match.", "error");
            return;
        }

        const button = registerForm.querySelector("button");
        button.disabled = true;
        button.textContent = "Creating account...";

        const { ok, result } = await postJson("/register", {
            username: document.getElementById("username").value,
            password: password,
        });

        button.disabled = false;
        button.textContent = "Create Account";

        if (ok) {
            showMessage(result.message + " Taking you to the login page...", "success");
            setTimeout(() => { window.location.href = "/login"; }, 1500);
        } else {
            showMessage(result.error, "error");
        }
    });
}