from fastapi import APIRouter

from app.api.v1 import admin, auth, health, me, scan

router = APIRouter()
router.include_router(health.router, tags=["health"])
router.include_router(auth.router)
router.include_router(me.router)
router.include_router(admin.router)
router.include_router(scan.router)
