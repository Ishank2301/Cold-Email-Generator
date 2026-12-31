"""Bound the network input and validate model output before drafting."""
import re
from time import monotonic
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

HOSTS = {"jobs.nike.com", "careers.microsoft.com", "jobs.lever.co", "boards.greenhouse.io"}
MAX_BYTES = 1_000_000


def careers_text(url):
    target = urlsplit(url)
    if (target.scheme != "https" or target.netloc not in HOSTS
            or any(c.isspace() for c in url) or "\\" in url):
        raise ValueError("Choose an approved HTTPS careers site.")
    deadline = monotonic() + 15
    with requests.get(url, timeout=(4, 5), stream=True, allow_redirects=False,
                      headers={"Accept-Encoding": "identity"}) as response:
        if response.status_code != 200 or "text/html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("Use a direct link to the HTML job description.")
        if response.headers.get("Content-Encoding", "identity") != "identity":
            raise ValueError("Compressed responses are not supported.")
        body = bytearray()
        for block in response.iter_content(8192):
            if monotonic() > deadline or len(body) + len(block) > MAX_BYTES:
                raise ValueError("The page is too large or took too long to load.")
            body.extend(block)
    return BeautifulSoup(bytes(body), "html.parser").get_text(" ", strip=True)[:40000]


def validate_jobs(raw):
    jobs = raw if isinstance(raw, list) else [raw]
    checked = []
    for job in jobs[:10]:
        if not isinstance(job, dict):
            continue
        role, description = job.get("role"), job.get("description")
        skills = job.get("skills")
        if isinstance(skills, str):
            skills = skills.split(",")
        if not isinstance(skills, list) or not all(isinstance(s, str) for s in skills):
            continue
        skills = [s.strip() for s in skills if s.strip()]
        if not skills or len(skills) > 40:
            continue
        if not isinstance(description, str) or not description.strip():
            continue
        if not isinstance(role, str) or not re.fullmatch(r"[\w +#(),/&-]{1,100}", role.strip()):
            continue
        experience = job.get("experience")
        checked.append({"role": role.strip(), "skills": skills, "description": description[:5000],
                        "experience": experience[:80] if isinstance(experience, str) else "Unspecified"})
    return checked


def draft(job, links, sender):
    if not re.fullmatch(r"[\w &,'’-]{1,80}", sender.strip()):
        raise ValueError("Review the sender name or organization.")
    # Use validated fields only. The model cannot invent a signature or a URL.
    parts = ["Hello,", f"I saw your opening for {job['role']}. Could your team use help with that work?"]
    if links:
        parts.append("Selected projects:\n" + "\n".join(links))
    parts.append("Would a short conversation about your priorities be helpful?")
    parts.append("Best,\n" + sender.strip())
    return "\n\n".join(parts)
