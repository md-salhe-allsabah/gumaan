from fastapi import APIRouter, HTTPException

from routes.feed.feed_json_handlers import (
    get_all_feed,
    get_feed,
    get_random_feed,
)

# Initialize the APIRouter instance.
# This object groups all feed-related routes and is imported into app.py via app.include_router().
feed_router = APIRouter(
    prefix="/feed",
    tags=["Feed"],
)


@feed_router.get(
    "/",
    summary="Health check for feed router",
    response_description="Returns health status with a feed-relevant Shayari by Mirza Ghalib.",
)
def get_feed_end_point_health():
    """
    Verify that the feed router is active and responsive.

    Returns:
        dict: Health status alongside a classic couplet.
    """
    return {
        "status": "ok",
        "poet": "Mirza Ghalib",
        "shayari": "Qasid ke aate aate khat ek aur likh rakhun, Main janta hun jo wo likhenge jawab mein.",
        "translation": "Before the messenger even arrives, let me write another letter; I already know what they will write in reply.",
    }


@feed_router.get(
    "/get_all_feed",
    summary="Retrieve all feed items",
    response_description="A list of all feed records loaded from JSON.",
)
def get_all_feed_end_point():
    """
    Fetch and return all available feed items.

    Returns:
        list[dict]: A collection of all feed objects.
    """
    return get_all_feed()


@feed_router.get(
    "/get_feed",
    summary="Retrieve a batch of 5 random feed items",
    response_description="A list of 5 randomly selected feed records.",
)
def get_feed_batch_end_point():
    """
    Fetch and return a random batch of 5 feed items.

    Raises:
        HTTPException: 404 error if no feed files are available.

    Returns:
        list[dict]: A batch of up to 5 random feed objects.
    """
    feed_batch = get_feed()
    if not feed_batch:
        raise HTTPException(status_code=404, detail="No feed items found")
    return feed_batch


@feed_router.get(
    "/get_random_feed",
    summary="Retrieve a single random feed item",
    response_description="A single random feed record loaded from JSON.",
)
def get_random_feed_end_point():
    """
    Fetch and return one randomly selected feed item.

    Raises:
        HTTPException: 404 error if no feed files are available.

    Returns:
        dict: A randomly selected feed record.
    """
    feed_item = get_random_feed()
    if feed_item is None:
        raise HTTPException(status_code=404, detail="No feed items found")
    return feed_item
