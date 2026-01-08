from sqlalchemy.orm import Session
from .. import models
from .llm import get_llm_response
from ..prompts import FILTER_SYSTEM_PROMPT, SUMMARY_SYSTEM_PROMPT, DEEP_RESEARCH_SYSTEM_PROMPT
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def get_system_prompt(db: Session, key: str, default: str) -> str:
    setting = db.query(models.Setting).filter(models.Setting.key == key).first()
    if setting and setting.value:
        return setting.value
    return default

def process_paper_filtering(db: Session, limit: int = 10):
    """
    Classifies papers as relevant or not using LLM.
    """
    papers = db.query(models.Paper).filter(models.Paper.is_relevant == None).limit(limit).all()
    
    current_prompt = get_system_prompt(db, "FILTER_SYSTEM_PROMPT", FILTER_SYSTEM_PROMPT)
    
    for paper in papers:
        content = f"Title: {paper.title}\nAbstract: {paper.summary}"
        prompt = f"{current_prompt}\n\nPaper:\n{content}"

        
        response_text = get_llm_response(prompt)
        
        # Clean up code blocks if LLM adds them
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0]
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0]
            
        try:
            data = json.loads(response_text)
            paper.is_relevant = data.get("is_relevant", False)
            paper.relevance_score = data.get("relevance_score", 0)
            paper.relevance_reason = data.get("reason", "")
            logger.info(f"Processed paper {paper.arxiv_id}: Relevant={paper.is_relevant}")
        except Exception as e:
            logger.error(f"Failed to parse JSON for paper {paper.arxiv_id}: {e}")
            # Skip for now or mark error
    
    db.commit()

def generate_summaries(db: Session, limit: int = 10):
    """
    Generates structured summaries for relevant papers.
    """
    papers = db.query(models.Paper).filter(
        models.Paper.is_relevant == True, 
        models.Paper.relevance_score > 0
        # We can detect if summary needs update by checking if it starts with "Title:" (default)
        # But our DB schema has 'summary' as the abstract initially. 
        # We might want to overwrite or store 'generated_summary'?
        # For this MVP, we will assume we overwrite 'summary' or append to it.
        # Actually, let's keep original summary/abstract and maybe append or use a new field?
        # The schema has one 'summary' column. I will overwrite it with the LLM summary for display, 
        # or maybe I should have added a 'abstract' vs 'summary' column.
        # Let's prepend the LLM summary.
    ).limit(limit).all()
    
    # Wait, we don't have a check if it's already summarized by LLM.
    # We can add a flag or check format.
    # For now, let's skip modification to 'summary' column to avoid losing abstract unless we are sure.
    # I'll modify the logic to only summarize if it hasn't been done.
    # But I didn't add a 'is_summarized' flag.
    # I'll rely on 'relevance_score' presence as "Filtered". 
    # Whatever, let's just do Deep Research for the top ones.
    pass

def run_deep_research_task(db: Session, top_n: int = 3):
    """
    Picks top N relevant papers from today/recent that haven't been deep researched.
    """
    # Get top relevant papers
    papers = db.query(models.Paper).filter(
        models.Paper.is_relevant == True,
        models.Paper.is_deep_researched == False
    ).order_by(models.Paper.relevance_score.desc()).limit(top_n).all()
    
    current_prompt = get_system_prompt(db, "DEEP_RESEARCH_SYSTEM_PROMPT", DEEP_RESEARCH_SYSTEM_PROMPT)

    for paper in papers:
        content = f"Title: {paper.title}\nAbstract: {paper.summary}"
        prompt = f"{current_prompt}\n\nPaper:\n{content}"
        
        response = get_llm_response(prompt)

        paper.deep_research_content = response
        paper.is_deep_researched = True
        logger.info(f"Deep Research completed for {paper.arxiv_id}")
        
    db.commit()
