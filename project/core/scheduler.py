import logging
from datetime import time
from typing import Callable

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from project.core.reports import morning_report, afternoon_report, night_report

logger = logging.getLogger(__name__)


def create_scheduler(timezone: str) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone=timezone)
    return scheduler


def _add_job(
    scheduler: AsyncIOScheduler,
    func: Callable,
    trigger: CronTrigger,
    job_id: str,
) -> None:
    if scheduler.get_job(job_id):
        return
    scheduler.add_job(func, trigger=trigger, id=job_id, replace_existing=True)
    logger.info("Scheduled job %s at %s", job_id, trigger)


def schedule_reports(scheduler: AsyncIOScheduler) -> None:
    morning = CronTrigger(hour=9, minute=0)
    afternoon = CronTrigger(hour=15, minute=0)
    night = CronTrigger(hour=22, minute=0)

    _add_job(scheduler, morning_report, morning, "morning_report")
    _add_job(scheduler, afternoon_report, afternoon, "afternoon_report")
    _add_job(scheduler, night_report, night, "night_report")
