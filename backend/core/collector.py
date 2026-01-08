import arxiv
import datetime
from sqlalchemy.orm import Session
from .. import models
import logging

logger = logging.getLogger(__name__)

SEARCH_QUERIES = [
    "\"LLM compression\"",
    "\"On-Device LLM\"",
    "\"Edge AI\"",
    "\"TinyML\"",
    "\"NPU architecture\"",
    "\"Model quantization\"",
    "\"Small Language Models\""
]

def fetch_arxiv_papers(db: Session, max_results: int = 50):
    """
    Fetches papers from ArXiv based on queries.
    Filters for papers published in the last 60 days.
    """
    client = arxiv.Client()
    
    # Construct query: OR combined
    query = " OR ".join(SEARCH_QUERIES)
    
    # Sort by submitted date descending
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )
    
    cutoff_date = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=60)
    
    new_papers_count = 0
    
    for result in client.results(search):
        # Filter by date
        if result.published < cutoff_date:
            continue
            
        # Check if already exists
        existing = db.query(models.Paper).filter(models.Paper.arxiv_id == result.get_short_id()).first()
        if existing:
            continue
            
        # Create Paper entry
        paper = models.Paper(
            arxiv_id=result.get_short_id(),
            title=result.title,
            authors=", ".join([a.name for a in result.authors]),
            published_date=result.published,
            summary=result.summary,
            url=result.entry_id,
            source="arxiv",
            is_relevant=None # Pending LLM filter
        )
        db.add(paper)
        new_papers_count += 1
        
    db.commit()
    logger.info(f"Fetched {new_papers_count} new papers from ArXiv.")
    return new_papers_count
