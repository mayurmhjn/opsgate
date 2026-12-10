import logging

logger = logging.getLogger(__name__)


def handle_order(request):
    order = request.json()
    logger.info("order received id=%s", order["id"])
    return {"status": "accepted", "id": order["id"]}
