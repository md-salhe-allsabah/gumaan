from fastapi import APIRouter, HTTPException

from routes.poems.poem_json_handlers import (
    get_all_poems,
    get_poem_json,
    get_random_poem_json,
)

# Initialize the APIRouter instance.
# This object groups all poem-related routes and is imported into app.py via app.include_router().
poem_router = APIRouter(
    prefix="/poems",
    tags=["Poems"],
)


@poem_router.get(
    "/",
    summary="Health check for poems router",
    response_description="Returns health status with a poetic Shayari.",
)
def get_poem_end_point_health():
    """
    Verify that the poems router is active and responsive.

    Returns:
        dict: Health status alongside a classic couplet.
    """
    return {
        "status": "ok",
        "poet": "Mirza Ghalib",
        "shayari": "Hazaaron khwahishein aisi ke har khwahish pe dam nikle, Bahut niklay mere armaan, lekin phir bhi kam nikle.",
        "translation": "Thousands of desires, each worth dying for; many of them I have realized, yet I yearn for more."
    }


@poem_router.get(
    "/get_all_poems",
    summary="Retrieve all poems",
    response_description="A list of poem records loaded from JSON.",
)
def get_poem_end_point():
    """
    Fetch and return all available poems.

    Calls the JSON handler utility to load poem data from storage and
    returns the parsed result as a JSON response.

    Returns:
        list[dict]: A collection of poem objects.
    """
    poems = get_all_poems()
    return poems


@poem_router.get(
    "/poem/{poem_id}",
    summary="Retrieve a single poem by ID",
    response_description="A single poem record loaded from JSON.",
)
def get_poem(poem_id: int):
    """
    Fetch and return a single poem by its unique ID.

    Args:
        poem_id (int): The unique ID of the poem to retrieve.

    Raises:
        HTTPException: 404 error if no poem matches the provided ID.

    Returns:
        dict: The requested poem record.
    """
    poem = get_poem_json(poem_id)
    if poem is None:
        raise HTTPException(status_code=404, detail=f"Poem with ID {poem_id} not found")
    return poem


@poem_router.get(
    "/get_random_poem",
    summary="Retrieve a random poem",
    response_description="A random poem record loaded from JSON.",
)
def get_random_poem():
    """
    Fetch and return a randomly selected poem.

    Raises:
        HTTPException: 404 error if no poem files are available.

    Returns:
        dict: A randomly selected poem record.
    """
    poem = get_random_poem_json()
    if poem is None:
        raise HTTPException(status_code=404, detail="No poems found")
    return poem
