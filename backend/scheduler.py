from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from .database import SessionLocal
from .core.collector import fetch_arxiv_papers
from .core.processor import process_paper_filtering, run_deep_research_task
import logging
from .config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

scheduler = BackgroundScheduler()

def job_pipeline():
    """
    Full pipeline: Fetch -> Filter -> Deep Research
    """
    logger.info("Starting scheduled pipeline...")
    db = SessionLocal()
    try:
        # 1. Fetch
        fetch_arxiv_papers(db)
        
        # 2. Filter
        process_paper_filtering(db)
        
        # 3. Deep Research (Top 3)
        run_deep_research_task(db)
        
        logger.info("Pipeline completed successfully.")
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
    finally:
        db.close()

def start_scheduler():
    if not scheduler.running:
        # Schedule jobs based on config
        for hour in settings.SCHEDULE_HOURS:
            scheduler.add_job(
                job_pipeline,
                CronTrigger(hour=hour, minute=0),
                id=f"pipeline_{hour}",
                replace_existing=True
            )
            logger.info(f"Scheduled pipeline for {hour}:00")
            
        scheduler.start()
        logger.info("Scheduler started.")

def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown()
