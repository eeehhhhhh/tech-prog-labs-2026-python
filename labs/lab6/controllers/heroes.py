from urllib.parse import quote

from fastapi import APIRouter, Response

from ..api_error import ApiError
from ..dependencies import Game
from ..requests import CreateHeroRequest
from ..responses import HeroResponse


router = APIRouter(
    prefix="/api/v1/heroes",
    tags=["Герои"]
)


@router.get("")
def heroes(game: Game) -> list[HeroResponse]:
    return game.heroes()


@router.get(
    "/{heroName}",
    responses={404: {"model": ApiError}}
)
def hero(heroName: str, game: Game) -> HeroResponse:
    return game.hero(heroName)


@router.post(
    "",
    status_code=201,
    responses={
        201: {
            "description": "Герой создан",
            "headers": {
                "Location": {
                    "schema": {"type": "string"}
                }
            }
        },
        409: {"model": ApiError}
    }
)
def create_hero(
    request: CreateHeroRequest,
    response: Response,
    game: Game
) -> HeroResponse:

    hero = game.create_hero(request)

    response.headers["Location"] = (
        f"/api/v1/heroes/{quote(hero.name, safe='')}"
    )

    return hero