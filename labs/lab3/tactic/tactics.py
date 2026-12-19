from abc import ABC, abstractmethod
from enum import Enum


class Action(Enum):
    ATTACK = (1.0, 1.0)
    POWER_STRIKE = (1.5, 1.5)
    DEFEND = (0.5, 0.3)

    def __init__(self, attack, incoming):
        self.attack_multiplier = attack
        self.incoming_multiplier = incoming


class Tactic(ABC):
    @abstractmethod
    def choose_action(self, round_number, hero, enemy):
        pass


class BalancedTactic(Tactic):
    code = "balanced"
    display_name = "Сбалансированная"
    description = "Обычные атаки"

    def choose_action(self, round_number, hero, enemy):
        return Action.ATTACK


class AggressiveTactic(Tactic):
    code = "aggressive"
    display_name = "Агрессивная"
    description = "Мощные удары против сильных противников"

    def choose_action(self, round_number, hero, enemy):
        if enemy.health > hero.health:
            return Action.POWER_STRIKE
        return Action.ATTACK


class CautiousTactic(Tactic):
    code = "cautious"
    display_name = "Осторожная"
    description = "Защита при низком здоровье"

    def choose_action(self, round_number, hero, enemy):
        if hero.health < hero.max_health * 0.4 and round_number % 2 == 0:
            return Action.DEFEND
        return Action.ATTACK