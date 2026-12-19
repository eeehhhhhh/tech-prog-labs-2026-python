from unittest.mock import Mock, patch

from labs.lab3.defense.damage import Damage
from labs.lab3.defense.handlers import (
    DamageHandler,
    EvasionHandler,
    ArmorHandler,
    BarrierHandler,
)


class TestDefense:

    def test_evasion_success(self):
        handler = EvasionHandler(0.3)
        next_handler = Mock(spec=DamageHandler)
        handler.set_next(next_handler)
        damage = Damage(40)

        with patch("labs.lab3.defense.handlers.Dice") as dice:
            dice.return_value.chance.return_value = True
            handler.handle(damage)

        assert damage.amount == 0
        next_handler.handle.assert_not_called()

    def test_evasion_failure(self):
        handler = EvasionHandler(0.3)
        next_handler = Mock(spec=DamageHandler)
        handler.set_next(next_handler)
        damage = Damage(40)

        with patch("labs.lab3.defense.handlers.Dice") as dice:
            dice.return_value.chance.return_value = False
            handler.handle(damage)

        assert damage.amount == 40
        next_handler.handle.assert_called_once_with(damage)

    def test_armor_reduces_damage(self):
        damage = Damage(40)
        ArmorHandler(0.25).handle(damage)

        assert damage.amount == 30

    def test_armor_minimum_damage(self):
        damage = Damage(40)
        ArmorHandler(1.0).handle(damage)

        assert damage.amount == 1

    def test_barrier_partial_absorption(self):
        damage = Damage(40)
        BarrierHandler(30).handle(damage)

        assert damage.amount == 10

    def test_barrier_full_absorption(self):
        damage = Damage(20)
        BarrierHandler(30).handle(damage)

        assert damage.amount == 0

    def test_barrier_depletion(self):
        barrier = BarrierHandler(30)

        first = Damage(20)
        barrier.handle(first)

        second = Damage(20)
        barrier.handle(second)

        assert first.amount == 0
        assert second.amount == 10

    def test_full_chain(self):
        evasion = EvasionHandler(0)
        armor = ArmorHandler(0.25)
        barrier = BarrierHandler(10)

        evasion.set_next(armor).set_next(barrier)

        damage = Damage(40)
        evasion.handle(damage)

        assert damage.amount == 20