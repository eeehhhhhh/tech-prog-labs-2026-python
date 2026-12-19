from fastapi import APIRouter

from ..dependencies import Game
from ..responses import (
    HeroClassResponse,
    ItemResponse,
    LocationResponse,
    TacticResponse
)


router = APIRouter(
    prefix="/api/v1",
    tags=["Игровой каталог"]
)


@router.get("/hero-classes")
def hero_classes(game: Game) -> list[HeroClassResponse]:
    return game.hero_classes()


@router.get("/locations")
def locations(game: Game) -> list[LocationResponse]:
    return game.locations()


@router.get("/tactics")
def tactics(game: Game) -> list[TacticResponse]:
    return game.tactics()


@router.get("/shop/items")
def shop(game: Game) -> list[ItemResponse]:
    return game.shop()