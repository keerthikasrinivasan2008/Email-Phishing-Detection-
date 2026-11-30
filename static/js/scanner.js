const scanButton = document.getElementById("scan-button");
const emailBox = document.getElementById("email-text");
const messageBox = document.getElementById("message");
const resultBox = document.getElementById("result");
const badge = document.getElementById("badge");
const riskLevel = document.getElementById("risk-level");
const scoreText = document.getElementById("score-text");
const scoreBar = document.getElementById("score-bar");
const explanation = document.getElementById("explanation");
const disclaimer = resultBox.querySelector(".disclaimer");

function showError(text) {
    messageBox.textContent = text;
    messageBox.className = "message error";
}

function clearError() {
    messageBox.textContent = "";
    messageBox.className = "message";
}

function makeSection(title, items, emptyText) {
    const section = document.createElement("div");
    section.style.marginBottom = "18px";

    const heading = document.createElement("h4");
    heading.textContent = title;
    heading.style.marginBottom = "8px";
    section.appendChild(heading);

    if (items.length === 0) {
        const empty = document.createElement("p");
        empty.textContent = emptyText;
        empty.style.color = "var(--muted)";
        section.appendChild(empty);
        return section;
    }

    const list = document.createElement("ul");
    list.style.paddingLeft = "20px";
    items.forEach((text) => {
        const item = document.createElement("li");
        item.textContent = text;
        item.style.marginBottom = "6px";
        item.style.wordBreak = "break-all";
        list.appendChild(item);
    });
    section.appendChild(list);
    return section;
}

function renderAnalysis(analysis) {
    const old = document.getElementById("analysis");
    if (old) old.remove();

    const wrapper = document.createElement("div");
    wrapper.id = "analysis";
    wrapper.style.marginTop = "22px";

    const linkItems = analysis.links.map((link) =>
        link.warnings.length === 0
            ? link.url + "  (no warnings)"
            : link.url + "  :  " + link.warnings.join("; ")
    );

    wrapper.appendChild(makeSection(
        "Links found: " + analysis.links_found,
        linkItems,
        "No links found in this email."
    ));
    wrapper.appendChild(makeSection(
        "Suspicious writing patterns",
        analysis.text_findings,
        "No common phishing wording detected."
    ));

    resultBox.insertBefore(wrapper, disclaimer);
}

function renderHeatmap(pieces) {
    const box = document.getElementById("heatmap");
    box.textContent = "";

    pieces.forEach((piece) => {
        // Spaces, punctuation, and words the model ignores stay plain
        if (piece.intensity === 0) {
            box.appendChild(document.createTextNode(piece.text));
            return;
        }

        const span = document.createElement("span");
        span.textContent = piece.text;

        const isPhishing = piece.value > 0;
        const color = isPhishing ? "239, 68, 68" : "34, 197, 94";
        const alpha = 0.25 + 0.55 * piece.intensity;
        span.style.background = "rgba(" + color + ", " + alpha.toFixed(2) + ")";
        span.style.borderRadius = "4px";
        span.style.padding = "2px 1px";
        span.title = (isPhishing ? "Pushes toward phishing: " : "Pushes toward safe: ")
            + Math.abs(piece.value).toFixed(3);

        box.appendChild(span);
    });
}

function showResult(data) {
    const isPhishing = data.prediction === "Phishing";
    const probability = data.phishing_probability;

    badge.textContent = isPhishing ? "PHISHING" : "SAFE";
    badge.className = "badge " + (isPhishing ? "phishing" : "safe");
    riskLevel.textContent = data.risk_level;
    scoreText.textContent = probability + "%";
    explanation.textContent = data.explanation.length
        ? data.explanation.join(", ")
        : "No single word stood out strongly.";

    if (data.heatmap) {
        renderHeatmap(data.heatmap);
    }
    if (data.analysis) {
        renderAnalysis(data.analysis);
    }

    resultBox.classList.add("show");

    // Start the bar at zero, then animate it up to the score
    scoreBar.style.width = "0%";
    setTimeout(() => { scoreBar.style.width = probability + "%"; }, 50);
}

scanButton.addEventListener("click", async () => {
    clearError();
    const text = emailBox.value.trim();
    if (!text) {
        showError("Please paste the email text first.");
        return;
    }

    scanButton.disabled = true;
    scanButton.textContent = "Analyzing...";
    resultBox.classList.remove("show");

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: text }),
        });
        const data = await response.json();

        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }
        if (!response.ok) {
            showError(data.error || "Something went wrong.");
            return;
        }
        showResult(data);
    } catch (error) {
        showError("Could not reach the server. Is app.py still running?");
    } finally {
        scanButton.disabled = false;
        scanButton.textContent = "Scan Email";
    }
});