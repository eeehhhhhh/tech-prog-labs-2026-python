
from ..event.game_events import GameEventType
from .achievement import Achievement


class AchievementTracker:
    def on_event(self, event):
        hero = event.hero

        if event.type == GameEventType.VICTORY:
            self._grant(hero, Achievement.FIRST_BLOOD)

            if "дракон" in str(event.expedition.enemy).lower():
                self._grant(hero, Achievement.DRAGON_SLAYER)

            loot = event.expedition.loot
            if loot is not None and loot.enchantments:
                self._grant(hero, Achievement.LUCKY)

        if event.type == GameEventType.LEVEL_UP and hero.level >= 5:
            self._grant(hero, Achievement.VETERAN)

    def _grant(self, hero, achievement):
        if hero.unlock(achievement):
            print(f"Получено достижение: {achievement.value}")
