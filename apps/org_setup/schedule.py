from djangospice.scheduler import Schedule

import logging

logger = logging.getLogger(__name__)


def scheduler_test():
    logger.info("Djangospice scheduled task executed successfully.")


def register(schedule: Schedule):
    schedule.call(scheduler_test).every_minute()