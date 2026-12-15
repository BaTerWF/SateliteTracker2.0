"""Schedule TLE refreshes; the refresh service owns the work itself."""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from src.core.config import settings
from src.services.tle_refresh import update_satellite_group


class TLEScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler(timezone='UTC')

    def start(self):
        if self.scheduler.running:
            return
        hour, minute = map(int, settings.TLE_UPDATE_TIME.split(':'))
        self.scheduler.add_job(
            update_satellite_group,
            trigger=CronTrigger(hour=hour, minute=minute, timezone='UTC'),
            args=[settings.TLE_UPDATE_GROUP],
            id='daily_tle_refresh', replace_existing=True, coalesce=True,
            max_instances=1, misfire_grace_time=3600,
        )
        self.scheduler.start()

    def shutdown(self):
        if self.scheduler.running:
            self.scheduler.shutdown()


scheduler = TLEScheduler()
