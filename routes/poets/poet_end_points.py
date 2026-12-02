from fastapi import APIRouter, HTTPException

from routes.poets.poet_json_handlers import (
    get_all_poets,
    get_poet_json,
    get_random_poet_json,
)

# Initialize the APIRouter instance.
# This object groups all poet-related routes and is imported into app.py via app.include_router().
poet_router = APIRouter(
    prefix="/poets",
    tags=["Poets"],
)


@poet_router.get(
    "/",
    summary="Health check for poets router",
    response_description="Returns health status with a poetic Shayari.",
)
def get_poet_end_point_health():
    return {
        "status": "ok",
        "poet": "md salhe allsabah",
        "shayari": "Har dhadkan mein ishq ki rawaani zinda hai, Shukriya khuda ka, abhi yeh API zinda hai.",
        "translation": "In every heartbeat, the flow of passion is alive; thanks to the Almighty, this API is still alive."
    }


@poet_router.get(
    "/get_all_poets",
    summary="Retrieve all poets",
    response_description="A list of poet records loaded from JSON.",
)
def get_poet_end_point():
    """
    Fetch and return all available poets.

    Calls the JSON handler utility to load poet data from storage and
    returns the parsed result as a JSON response.

    Returns:
        list[dict]: A collection of poet objects.
    """
    poets = get_all_poets()
    return poets


@poet_router.get(
    "/poet/{poet_id}",
    summary="Retrieve a single poet by ID",
    response_description="A single poet record loaded from JSON.",
)
def get_poet(poet_id: int):
    poet = get_poet_json(poet_id)
    if poet is None:
        raise HTTPException(status_code=404, detail=f"Poet with ID {poet_id} not found")
    return poet


@poet_router.get(
    "/get_random_poet",
    summary="Retrieve a random poet",
    response_description="A random poet record loaded from JSON.",
)
def get_random_poet():
    poet = get_random_poet_json()
    if poet is None:
        raise HTTPException(status_code=404, detail="No poets found")
    return poet
