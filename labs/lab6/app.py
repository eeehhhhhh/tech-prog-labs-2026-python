from asyncio import Lock
from pathlib import Path

from fastapi import FastAPI

from labs.lab3.item.default_catalog import create_default_catalog
from labs.lab3.world.locations import (
    Forest,
    Crypt,
    DragonLair,
    HauntedManor
)
from labs.lab3.camp.merchant import Merchant
from labs.lab3.event.game_events import (
    GameEventPublisher,
    GameEventType
)
from labs.lab3.progress.achievement_tracker import AchievementTracker
from labs.lab3.progress.expedition_journal import ExpeditionJournal
from labs.lab3.storage.file_hero_repository import FileHeroRepository
from labs.lab3.storage.caching_hero_repository import CachingHeroRepository
from labs.lab3.game.game_facade import GameFacade

from .api_error import ApiError
from .controllers import catalog, gameplay, heroes
from .handlers import register_handlers
from .service import GameApiService


def create_app(save_file=Path("saves/api-heroes.json")):
    app = FastAPI(
        title="RPG Game API",
        version="1.0",
        openapi_url="/openapi",
        docs_url="/docs",
        swagger_ui_parameters={"tryItOutEnabled": True},
        responses={
            "4XX": {"model": ApiError},
            500: {"model": ApiError}
        }
    )

    item_catalog = create_default_catalog()

    locations = [
        Forest(item_catalog),
        HauntedManor(item_catalog),
        Crypt(item_catalog),
        DragonLair(item_catalog)
    ]

    merchant = Merchant(
        item_catalog,
        [
            "iron-sword",
            "ember-staff",
            "chainmail",
            "leather-armor",
            "knight-blade",
            "crypt-mail"
        ]
    )

    repository = CachingHeroRepository(
        FileHeroRepository(save_file, item_catalog)
    )

    publisher = GameEventPublisher()
    journal = ExpeditionJournal()
    tracker = AchievementTracker()

    publisher.subscribe(GameEventType.VICTORY, journal)
    publisher.subscribe(GameEventType.DEFEAT, journal)

    publisher.subscribe(GameEventType.VICTORY, tracker)
    publisher.subscribe(GameEventType.LEVEL_UP, tracker)

    game = GameFacade(
        repository,
        locations,
        merchant,
        publisher,
        journal,
        catalog=item_catalog
    )

    app.state.game = GameApiService(game)
    app.state.game_lock = Lock()

    app.include_router(catalog.router)
    app.include_router(heroes.router)
    app.include_router(gameplay.router)

    register_handlers(app)

    return app


app = create_app()