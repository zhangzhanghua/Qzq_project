from fastapi import APIRouter
from .auth import router as auth_router
from .users import router as users_router
from .devices import router as devices_router
from .maintenance_templates import router as maintenance_templates_router
from .maintenance_tasks import router as maintenance_tasks_router
from .maintenance_records import router as maintenance_records_router
from .statistics import router as statistics_router
from .organizations import router as organizations_router

api_router = APIRouter(prefix="/api")

api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(devices_router)
api_router.include_router(maintenance_templates_router)
api_router.include_router(maintenance_tasks_router)
api_router.include_router(maintenance_records_router)
api_router.include_router(statistics_router)
api_router.include_router(organizations_router)
