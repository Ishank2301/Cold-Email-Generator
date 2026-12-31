import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT = Path(__file__).resolve().parent / "resource" / "my_portfolio.csv"


def version(data):
    return sha256(b"portfolio-v2:" + data).hexdigest()


class Portfolio:
    def __init__(self, file_path=None, client=None, snapshot=None):
        self.file_path = Path(file_path or DEFAULT).resolve()
        raw = self.file_path.read_bytes() if snapshot is None else snapshot
        self.version = version(raw)
        reader = csv.DictReader(StringIO(raw.decode("utf-8-sig")))
        if not {"Techstack", "Links"}.issubset(reader.fieldnames or []):
            raise ValueError("Expected Techstack and Links columns.")
        self.rows = {}
        for row in reader:
            stack = (row.get("Techstack") or "").strip()
            link = (row.get("Links") or "").strip()
            parts = urlsplit(link)
            if (not stack or not parts.hostname or parts.scheme != "https"
                    or parts.username is not None or any(c.isspace() for c in link)):
                raise ValueError(f"Check the technology and HTTPS link on row {reader.line_num}.")
            key = (row.get("ProjectID") or stack).strip().casefold()
            identifier = sha256(key.encode()).hexdigest()
            if not key or identifier in self.rows:
                raise ValueError("Use unique ProjectID values for projects with identical stacks.")
            self.rows[identifier] = (stack, link)
        if not self.rows:
            raise ValueError("Add at least one project.")
        if client is None:
            import chromadb
            client = chromadb.PersistentClient("vectorstore")
        # Separate snapshots keep concurrent Streamlit reruns consistent.
        self.collection = client.get_or_create_collection(name="portfolio-" + self.version[:48])

    def load_portfolio(self):
        self.collection.upsert(
            ids=list(self.rows),
            documents=[stack for stack, _ in self.rows.values()],
            metadatas=[{"links": link} for _, link in self.rows.values()],
        )

    def query_links(self, skills):
        if isinstance(skills, str):
            skills = [skills]
        terms = [s.strip() for s in (skills or []) if isinstance(s, str) and s.strip()]
        if not terms:
            return []
        results = self.collection.query(query_texts=[" ".join(terms)], n_results=min(2, len(self.rows)))
        # Resolve against this approved snapshot, never against stale link metadata.
        ids = (results.get("ids") or [[]])[0]
        return [self.rows[key][1] for key in ids if key in self.rows]
