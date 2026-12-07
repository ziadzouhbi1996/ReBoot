"""Main API entry point. Interactive docs: /api/v1/docs"""

from ninja import NinjaAPI

from accounts.api import router as auth_router
from accounts.exceptions import FieldErrors
from core.api import router as core_router

api = NinjaAPI(
    title="ReBoot API",
    version="1.0.0",
    description="API for the ReBoot laptop store (storefront, mobile app, integrations).",
    urls_namespace="api",
)


@api.exception_handler(FieldErrors)
def field_errors(request, exc: FieldErrors):
    return api.create_response(request, {"detail": exc.message, "errors": exc.errors}, status=400)


api.add_router("/", core_router)
api.add_router("/auth", auth_router)
# Next routers as the apps are built:
# api.add_router("/catalog", catalog_router)
# api.add_router("/orders", orders_router)
# api.add_router("/trade-ins", trade_in_router)
