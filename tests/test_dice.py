import pytest
from labs.lab3.core.dice import Dice


class TestDice:

    @pytest.fixture(autouse=True)
    def reset_dice(self):
        Dice().reseed(2026)

    def test_same_instance(self):
        assert Dice() is Dice()

    def test_roll_bounds(self):
        for _ in range(100):
            assert 1 <= Dice().roll(1, 6) <= 6

    def test_equal_bounds(self):
        assert Dice().roll(7, 7) == 7

    def test_chance(self):
        assert Dice().chance(0) is False
        assert Dice().chance(1) is True

    def test_pick(self):
        options = ["Sword", "Shield", "Staff"]
        for _ in range(100):
            assert Dice().pick(options) in options

    def test_pick_single_element(self):
        element = object()
        assert Dice().pick([element]) is element

    def test_reseed(self):
        Dice().reseed(42)
        first = [Dice().roll(1, 100) for _ in range(10)]

        Dice().reseed(42)
        second = [Dice().roll(1, 100) for _ in range(10)]

        assert first == second

    def test_next_seed(self):
        assert 0 <= Dice().next_seed() < 1_000_000