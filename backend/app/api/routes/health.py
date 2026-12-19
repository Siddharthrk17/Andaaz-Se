"""Health-check endpoint reporting live service status and active configuration."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request

from app.core.config import Settings, get_settings
from app.schemas.common import ConfiguredModules, HealthResponse

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Check backend service health",
)
async def get_health(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> HealthResponse:
    """Return live service health metadata without exposing sensitive credentials."""
    now = datetime.now(timezone.utc)
    started_at: datetime = getattr(request.app.state, "started_at", now)
    uptime_seconds = max(0.0, (now - started_at).total_seconds())

    return HealthResponse(
        status="healthy",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env.value,
        timestamp=now,
        uptime_seconds=round(uptime_seconds, 3),
        modules=ConfiguredModules(
            storage=settings.storage_backend.value,
            repository=settings.repository_backend.value,
            ai_provider=settings.ai_provider.value,
            stt_provider=settings.stt_provider.value,
        ),
    )
