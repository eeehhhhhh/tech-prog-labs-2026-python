from fastapi import APIRouter

from ..api_error import ApiError
from ..dependencies import Game
from ..requests import (
    ExpeditionRequest,
    InventoryRequest,
    PurchaseRequest
)
from ..responses import (
    EquipmentChangeResponse,
    ExpeditionResponse,
    ExpeditionResultResponse,
    TradeResponse
)


router = APIRouter(
    prefix="/api/v1/heroes/{heroName}",
    tags=["Игра"],
    responses={404: {"model": ApiError}}
)


@router.post(
    "/purchases",
    responses={409: {"model": ApiError}}
)
def buy(
    heroName: str,
    request: PurchaseRequest,
    game: Game
) -> TradeResponse:
    return game.buy(heroName, request)


@router.post("/sales")
def sell(
    heroName: str,
    request: InventoryRequest,
    game: Game
) -> TradeResponse:
    return game.sell(heroName, request)


@router.post("/equipment-changes")
def equip(
    heroName: str,
    request: InventoryRequest,
    game: Game
) -> EquipmentChangeResponse:
    return game.equip(heroName, request)


@router.post("/expeditions")
def explore(
    heroName: str,
    request: ExpeditionRequest,
    game: Game
) -> ExpeditionResultResponse:
    return game.explore(heroName, request)


@router.get("/expeditions")
def journal(
    heroName: str,
    game: Game
) -> list[ExpeditionResponse]:
    return game.journal(heroName)