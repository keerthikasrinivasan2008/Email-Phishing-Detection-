"""Checks an email for suspicious links and common phishing wording.

These checks only read the text. Nothing is opened, fetched, or clicked.
"""
import re
from urllib.parse import urlparse

URL_PATTERN = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.IGNORECASE)
IP_ADDRESS_PATTERN = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rebrand.ly",
}
SUSPICIOUS_DOMAIN_WORDS = [
    "login", "verify", "secure", "account", "update", "confirm", "signin", "banking", "password",
]
URGENT_PHRASES = [
    "urgent", "immediately", "within 24 hours", "suspended", "expire",
    "act now", "final warning", "unauthorized", "locked",
]
SENSITIVE_REQUESTS = [
    "password", "otp", "social security", "bank account",
    "credit card", "pin number", "login details", "verify your identity",
]
GENERIC_GREETINGS = ["dear customer", "dear user", "dear account holder", "dear client"]


def find_urls(text):
    """Finds web addresses in the text and removes trailing punctuation."""
    urls = URL_PATTERN.findall(text)
    return [url.rstrip(".,;:!?)") for url in urls]


def check_url(url):
    """Returns a list of warnings for one web address."""
    warnings = []
    full_url = url if url.lower().startswith("http") else "http://" + url

    try:
        parsed = urlparse(full_url)
        host = (parsed.hostname or "").lower()
    except ValueError:
        return ["Address is malformed"]

    if full_url.lower().startswith("http://"):
        warnings.append("Uses unencrypted http instead of https")
    if IP_ADDRESS_PATTERN.match(host):
        warnings.append("Uses a raw IP address instead of a domain name")
    if host in SHORTENER_DOMAINS:
        warnings.append("Link shortener hides the real destination")
    if "@" in parsed.netloc:
        warnings.append("Contains '@', which can disguise the real website")
    if host.count(".") >= 4:
        warnings.append("Many subdomains, a common trick to look official")
    if ".xn--" in host or host.startswith("xn--"):
        warnings.append("Uses special characters that can imitate real sites")

    matched_words = [word for word in SUSPICIOUS_DOMAIN_WORDS if word in host]
    if matched_words:
        warnings.append("Domain contains sensitive-looking words: " + ", ".join(matched_words))

    return warnings


def check_text_patterns(text):
    """Looks for urgent wording, requests for sensitive data, and generic greetings."""
    lower = text.lower()
    findings = []

    urgent = [phrase for phrase in URGENT_PHRASES if phrase in lower]
    if urgent:
        findings.append("Creates urgency: " + ", ".join(urgent))

    sensitive = [phrase for phrase in SENSITIVE_REQUESTS if phrase in lower]
    if sensitive:
        findings.append("Asks for sensitive information: " + ", ".join(sensitive))

    if any(greeting in lower for greeting in GENERIC_GREETINGS):
        findings.append("Uses a generic greeting instead of your name")

    return findings


def analyze_email(text):
    """Builds the full link and pattern report shown on the scanner page."""
    urls = find_urls(text)
    link_reports = []
    for url in urls[:10]:
        link_reports.append({"url": url, "warnings": check_url(url)})

    return {
        "links_found": len(urls),
        "flagged_links": sum(1 for item in link_reports if item["warnings"]),
        "links": link_reports,
        "text_findings": check_text_patterns(text),
    }