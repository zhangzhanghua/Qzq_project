from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.pool import ThreadPoolExecutor, ProcessPoolExecutor
from ..core.config import settings

# 任务存储
jobstores = {
    "default": SQLAlchemyJobStore(url=settings.DATABASE_URL),
}

# 执行器
executors = {
    "default": ThreadPoolExecutor(10),
    "processpool": ProcessPoolExecutor(5),
}

# 任务默认配置
job_defaults = {
    "coalesce": True,
    "max_instances": 3,
    "misfire_grace_time": 3600,
}

# 创建调度器
scheduler = BackgroundScheduler(
    jobstores=jobstores,
    executors=executors,
    job_defaults=job_defaults,
    timezone="Asia/Shanghai",
)
