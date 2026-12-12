
import json
from pathlib import Path

from ..progress.achievement import Achievement
from ..hero.hero import Hero
from ..hero.hero_class import HeroClass
from ..item.enchantment import SHARP, FIERY


class FileHeroRepository:
    def __init__(self, path, catalog):
        self._path = Path(path)
        self._catalog = catalog

    def find_all(self):
        if not self._path.exists():
            return []

        text = self._path.read_text(encoding="utf-8")
        if not text.strip():
            return []

        data = json.loads(text)
        return [self._restore(entry) for entry in data]

    def find_by_name(self, name):
        return next(
            (h for h in self.find_all() if h.name == name),
            None
        )

    def save(self, hero):
        data = [
            self._snapshot(h)
            for h in self.find_all()
            if h.name != hero.name
        ]
        data.append(self._snapshot(hero))

        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

    def _save_item(self, item):
        return {
            "code": item.code,
            "enchantments": [e.name for e in item.enchantments]
        }

    def _load_item(self, data):
        item = self._catalog.create(data["code"])
        enchantments = {e.name: e for e in (SHARP, FIERY)}

        for name in data.get("enchantments", []):
            item.enchant(enchantments[name])

        return item

    def _snapshot(self, hero):
        return {
            "name": hero.name,
            "hero_class": hero.hero_class.name,
            "level": hero.level,
            "experience": hero.experience,
            "gold": hero.gold,
            "weapon": self._save_item(hero.weapon),
            "armor": self._save_item(hero.armor),
            "achievements": [a.name for a in hero.achievements],
            "inventory": [
                self._save_item(item) for item in hero.inventory
            ]
        }

    def _restore(self, data):
        return (
            Hero.Builder()
            .set_name(data["name"])
            .set_hero_class(HeroClass[data["hero_class"]])
            .set_level(data["level"])
            .set_experience(data["experience"])
            .set_gold(data["gold"])
            .set_weapon(self._load_item(data["weapon"]))
            .set_armor(self._load_item(data["armor"]))
            .set_inventory([
                self._load_item(item)
                for item in data["inventory"]
            ])
            .set_achievements([
                Achievement[name]
                for name in data.get("achievements", [])
])
            .build()
        )
