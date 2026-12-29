import pandas as pd
import chromadb
import uuid
from pathlib import Path


class Portfolio:
    def __init__(self, file_path=None):
        self.file_path = file_path or Path(__file__).parent / "resource" / "my_portfolio.csv"
        self.data = pd.read_csv(file_path)
        self.chroma_client = chromadb.PersistentClient("vectorstore")
        self.collection = self.chroma_client.get_or_create_collection(name="portfolio")

    # Portfolio Handling:
    def load_portfolio(self):
        if not self.collection.count():
            for _, row in self.data.iterrows():
                self.collection.add(
                    documents=row["Techstack"],
                    metadatas={"links": row["Links"]},
                    ids=[str(uuid.uuid4())],
                )

    def query_links(self, skills):
        if isinstance(skills, str):
            skills = [skills]
        terms = [str(s).strip() for s in (skills or []) if s and str(s).strip()]
        count = self.collection.count()
        if not terms or not count:
            return []
        results = self.collection.query(query_texts=[" ".join(terms)], n_results=min(2, count))
        groups = results.get("metadatas") or [[]]
        return [item["links"] for item in groups[0] if item and item.get("links")]
