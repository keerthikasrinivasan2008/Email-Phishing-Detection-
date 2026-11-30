// Shareable result cards. Each card is a 1080 x 1080 image, sized for LinkedIn.
// Cards use only the result numbers shown on the page. They never include
// the email text or the words that raised the score.

const CARD_SIZE = 1080;

function startCard() {
    const canvas = document.createElement("canvas");
    canvas.width = CARD_SIZE;
    canvas.height = CARD_SIZE;
    const ctx = canvas.getContext("2d");

    const background = ctx.createLinearGradient(0, 0, CARD_SIZE, CARD_SIZE);
    background.addColorStop(0, "#0b1020");
    background.addColorStop(0.6, "#1a1f4d");
    background.addColorStop(1, "#3b1f6b");
    ctx.fillStyle = background;
    ctx.fillRect(0, 0, CARD_SIZE, CARD_SIZE);

    // Soft glowing circles in two corners
    ctx.globalAlpha = 0.22;
    ctx.fillStyle = "#3b82f6";
    ctx.beginPath();
    ctx.arc(120, 120, 280, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#8b5cf6";
    ctx.beginPath();
    ctx.arc(960, 960, 320, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalAlpha = 1;

    ctx.textAlign = "center";
    ctx.fillStyle = "#94a3c4";
    ctx.font = "bold 40px Arial";
    ctx.fillText("PHISHGUARD", CARD_SIZE / 2, 110);

    return { canvas: canvas, ctx: ctx };
}

function saveCard(canvas, filename) {
    const link = document.createElement("a");
    link.download = filename;
    link.href = canvas.toDataURL("image/png");
    link.click();
}

function drawFooter(ctx, lines) {
    ctx.textAlign = "center";
    ctx.fillStyle = "#94a3c4";
    ctx.font = "30px Arial";
    let y = 960;
    lines.forEach((line) => {
        ctx.fillText(line, CARD_SIZE / 2, y);
        y += 46;
    });
}

function showCardNotice(text) {
    const box = document.getElementById("message");
    if (box) {
        box.textContent = text;
        box.className = "message error";
    }
}

function downloadScanCard() {
    const result = document.getElementById("result");
    if (!result || !result.classList.contains("show")) {
        showCardNotice("Scan an email first, then download its share card.");
        return;
    }

    const isPhishing = document.getElementById("badge").textContent === "PHISHING";
    const scoreLabel = document.getElementById("score-text").textContent;
    const riskLevel = document.getElementById("risk-level").textContent;
    const percent = Math.max(0, Math.min(100, parseFloat(scoreLabel) || 0));
    const accent = isPhishing ? "#ef4444" : "#22c55e";

    const card = startCard();
    const ctx = card.ctx;
    ctx.textAlign = "center";

    // Score ring: the coloured arc fills in proportion to the score
    ctx.lineWidth = 28;
    ctx.strokeStyle = "rgba(148, 163, 196, 0.25)";
    ctx.beginPath();
    ctx.arc(540, 430, 210, 0, Math.PI * 2);
    ctx.stroke();

    ctx.strokeStyle = accent;
    ctx.beginPath();
    ctx.arc(540, 430, 210, -Math.PI / 2, -Math.PI / 2 + (percent / 100) * Math.PI * 2);
    ctx.stroke();

    ctx.fillStyle = "#e6ecff";
    ctx.font = "bold 96px Arial";
    ctx.fillText(scoreLabel, 540, 450);
    ctx.fillStyle = "#94a3c4";
    ctx.font = "34px Arial";
    ctx.fillText("phishing risk", 540, 505);

    ctx.fillStyle = accent;
    ctx.font = "bold 68px Arial";
    ctx.fillText(isPhishing ? "PHISHING DETECTED" : "LOOKS SAFE", 540, 720);
    ctx.fillStyle = "#c4b5fd";
    ctx.font = "44px Arial";
    ctx.fillText(riskLevel, 540, 785);

    // Progress bar
    ctx.fillStyle = "rgba(148, 163, 196, 0.25)";
    ctx.fillRect(160, 830, 760, 26);
    ctx.fillStyle = accent;
    ctx.fillRect(160, 830, 760 * percent / 100, 26);

    drawFooter(ctx, [
        "Checked by a machine learning model.",
        "Estimates, not guaranteed proof.",
    ]);
    ctx.fillStyle = "#60a5fa";
    ctx.font = "bold 34px Arial";
    ctx.fillText("Scan your own emails at PhishGuard", 540, 1060);

    saveCard(card.canvas, "phishguard-scan-card.png");
}

function downloadGameCard() {
    const scoreCard = document.getElementById("score-card");
    if (!scoreCard || scoreCard.style.display !== "block") {
        showCardNotice("Reveal the AI's answers first, then download your share card.");
        return;
    }

    const youScore = document.getElementById("you-score").textContent;
    const aiScore = document.getElementById("ai-score").textContent;
    const verdict = document.getElementById("verdict").textContent;

    const card = startCard();
    const ctx = card.ctx;
    ctx.textAlign = "center";

    ctx.fillStyle = "#e6ecff";
    ctx.font = "bold 84px Arial";
    ctx.fillText("Beat the AI", 540, 240);
    ctx.fillStyle = "#94a3c4";
    ctx.font = "34px Arial";
    ctx.fillText("Six emails. Can you spot the phishing?", 540, 300);

    ctx.fillStyle = "#60a5fa";
    ctx.font = "bold 120px Arial";
    ctx.fillText(youScore, 300, 500);
    ctx.fillStyle = "#c4b5fd";
    ctx.fillText(aiScore, 780, 500);

    ctx.fillStyle = "#94a3c4";
    ctx.font = "bold 38px Arial";
    ctx.fillText("YOU", 300, 565);
    ctx.fillText("THE AI", 780, 565);

    ctx.fillStyle = "#e6ecff";
    ctx.font = "bold 58px Arial";
    ctx.fillText(verdict, 540, 720);

    ctx.fillStyle = "#60a5fa";
    ctx.font = "bold 34px Arial";
    ctx.fillText("Can you beat the AI? Try it at PhishGuard", 540, 1000);

    saveCard(card.canvas, "phishguard-beat-the-ai.png");
}

function makeShareButton(onClick) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn btn-primary";
    button.textContent = "Download share card";
    button.addEventListener("click", onClick);
    return button;
}

document.addEventListener("DOMContentLoaded", () => {
    // Scanner page: add the button to the top row of the result
    const result = document.getElementById("result");
    if (result && result.firstElementChild) {
        const button = makeShareButton(downloadScanCard);
        button.style.marginLeft = "auto";
        result.firstElementChild.appendChild(button);
    }

    // Beat the AI page: add the button beside "Play again"
    const scoreCard = document.getElementById("score-card");
    const againButton = document.getElementById("again-btn");
    if (scoreCard && againButton) {
        const button = makeShareButton(downloadGameCard);
        button.style.marginRight = "12px";
        scoreCard.insertBefore(button, againButton);
    }
});