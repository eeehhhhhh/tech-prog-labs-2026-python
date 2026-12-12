
class ExpeditionJournal:
    def __init__(self):
        self._entries = {}

    def on_event(self, event):
        self._entries.setdefault(event.hero.name, []).append(
            event.expedition
        )

    def get_entries(self, hero_name):
        return tuple(self._entries.get(hero_name, []))
