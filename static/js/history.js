const tableBody = document.getElementById("history-body");
const table = document.getElementById("history-table");
const emptyNote = document.getElementById("empty-note");
const messageBox = document.getElementById("message");

function makeTextCell(text) {
    const cell = document.createElement("td");
    cell.textContent = text;
    return cell;
}

function makeResultCell(prediction) {
    const cell = document.createElement("td");
    const badge = document.createElement("span");
    const isPhishing = prediction === "Phishing";
    badge.className = "badge " + (isPhishing ? "phishing" : "safe");
    badge.textContent = isPhishing ? "PHISHING" : "SAFE";
    cell.appendChild(badge);
    return cell;
}

function makePreviewCell(text) {
    const cell = document.createElement("td");
    cell.textContent = text;
    cell.style.maxWidth = "320px";
    cell.style.wordBreak = "break-word";
    return cell;
}

function makeReportCell(scanId) {
    const cell = document.createElement("td");
    const link = document.createElement("a");
    link.href = "/report/" + scanId;
    link.textContent = "Download PDF";
    cell.appendChild(link);
    return cell;
}

async function loadHistory() {
    try {
        const response = await fetch("/history");
        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }
        const data = await response.json();

        if (data.scans.length === 0) {
            emptyNote.style.display = "block";
            return;
        }

        data.scans.forEach((scan) => {
            const row = document.createElement("tr");
            row.appendChild(makeTextCell(scan.scanned_at));
            row.appendChild(makeResultCell(scan.prediction));
            row.appendChild(makeTextCell(scan.phishing_probability + "%"));
            row.appendChild(makePreviewCell(scan.email_preview));
            row.appendChild(makeReportCell(scan.id));
            tableBody.appendChild(row);
        });
        table.style.display = "table";
    } catch (error) {
        messageBox.textContent = "Could not load your history. Is app.py still running?";
        messageBox.className = "message error";
    }
}

loadHistory();