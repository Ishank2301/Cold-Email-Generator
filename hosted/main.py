import os
import re
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(docs_url=None, redoc_url=None)


def database():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=10, prepare_threshold=None)


@app.on_event("startup")
def setup():
    with database() as db:
        db.execute("SELECT pg_advisory_xact_lock(679208)")
        db.execute("CREATE TABLE IF NOT EXISTS daily_usage(day date PRIMARY KEY, total bigint NOT NULL)")


@app.get("/api/health")
def health():
    with database() as db:
        db.execute("SELECT total FROM daily_usage LIMIT 1")
    return {"status": "ok", "database": "connected"}


def record():
    with database() as db:
        db.execute("""INSERT INTO daily_usage VALUES((now() at time zone 'utc')::date, 1)
                      ON CONFLICT (day) DO UPDATE SET total=daily_usage.total+1""")


from urllib.parse import urlsplit


class Input(BaseModel):
    company: str = Field(min_length=1, max_length=200)
    role: str = Field(min_length=1, max_length=200)
    brief: str = Field(min_length=1, max_length=15000)
    sender: str = Field(min_length=1, max_length=100)
    projects: str = Field(max_length=5000)


def terms(text):
    return set(re.findall(r"[\w+#]+(?:\.[\w+#]+)*", text.casefold()))


@app.post("/api/draft")
def draft(data: Input):
    if any(not text.strip() for text in (data.sender, data.company, data.role, data.brief)):
        raise HTTPException(422, "Complete the sender, company, role and brief.")
    if any(len(value.splitlines()) != 1 or value != value.strip("\r\n")
           for value in (data.sender, data.company, data.role)):
        raise HTTPException(422, "Enter one line per sender, company and role.")
    wanted = terms(data.role + " " + data.brief)
    projects = []
    for idx, line in enumerate(data.projects.splitlines(), 1):
        if not line.strip():
            continue
        fields = [s.strip() for s in line.split("|")]
        if len(fields) not in (2, 3) or not all(fields[:2]):
            raise HTTPException(400, f"Use Name | skills | optional link on line {idx}")
        name, skills = fields[:2]
        url = fields[2] if len(fields) == 3 else ""
        if url:
            try:
                parts = urlsplit(url)
                if parts.scheme != "https" or not parts.hostname or parts.username or parts.password:
                    raise ValueError()
            except ValueError:
                raise HTTPException(400, f"Use a public HTTPS link on line {idx}") from None
        matches = wanted & terms(skills)
        if matches:
            projects.append((matches, f"• {name} ({skills})" + (" — " + url if url else "")))
    best = sorted(projects, key=lambda entry: -len(entry[0]))[:2]
    lines = [f"Hi {data.company} team,",
             f"I saw your opening for {data.role} and wanted to ask whether you would consider outside support for part of that work."]
    if best:
        lines.append("Here are examples that overlap with your requirements:\n" + "\n".join(item[1] for item in best))
    lines.extend(["Would a brief conversation about your priorities for this role be useful?", "Best,\n" + data.sender])
    record()
    return {"subject": f"Project support for {data.company} · {data.role}",
            "message": "\n\n".join(lines), "matches": sorted(set().union(*(x[0] for x in best)))}


app.mount("/", StaticFiles(directory=Path(__file__).parent / "web", html=True))
