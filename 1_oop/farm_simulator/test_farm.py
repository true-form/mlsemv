"""Автотесты игры. Запуск: python -m unittest test_farm.py"""
import tempfile
import unittest
from pathlib import Path

from entities import Animal, Chicken, Corn, Cow, Crop, Strawberry, Wheat
from farm import FEED_KEY, Barn, Farm
from game import Game


class CropTests(unittest.TestCase):
    def test_grows_only_when_watered(self):
        crop = Wheat()
        crop.night()                       # не полили — не растёт
        self.assertEqual(crop.days_grown, 0)
        for _ in range(Wheat.grow_days):
            crop.water()
            crop.night()
        self.assertTrue(crop.ready)
        self.assertEqual(crop.stage, "созрело")
        self.assertEqual(crop.harvest(), Wheat.harvest_amount)

    def test_stages_change(self):
        crop = Strawberry()
        stages = []
        for _ in range(Strawberry.grow_days + 1):
            stages.append(crop.stage)
            crop.water()
            crop.night()
        self.assertEqual(stages[0], "семя")
        self.assertEqual(stages[-1], "созрело")
        self.assertEqual(len(set(stages)), len(Crop.STAGES))

    def test_withers_without_water(self):
        crop = Corn()
        for _ in range(Crop.DRY_LIMIT):
            crop.night()
        self.assertTrue(crop.withered)
        self.assertEqual(crop.harvest(), 0)

    def test_rots_if_not_harvested(self):
        crop = Wheat(days_grown=Wheat.grow_days)
        for _ in range(Crop.ROT_LIMIT + 1):
            crop.night()
        self.assertTrue(crop.rotten)


class AnimalTests(unittest.TestCase):
    def test_young_animal_grows_when_fed(self):
        cow = Cow()
        for _ in range(Cow.grow_days):
            cow.fed = True
            cow.night()
        self.assertTrue(cow.is_mature)
        self.assertEqual(cow.stock, 0)     # продукцию даёт только взрослое животное
        cow.fed = True
        cow.night()
        self.assertEqual(cow.collect(), 1)

    def test_runs_away_from_hunger(self):
        hen = Chicken.adult()
        for _ in range(Animal.HUNGER_LIMIT):
            hen.night()
        self.assertTrue(hen.ran_away)


class BarnTests(unittest.TestCase):
    def test_capacity(self):
        barn = Barn(capacity=5)
        self.assertEqual(barn.put("egg", 8), 5)
        self.assertEqual(barn.free, 0)
        self.assertEqual(barn.take("egg", 2), 2)
        self.assertEqual(barn.count("egg"), 3)


class FarmTests(unittest.TestCase):
    def setUp(self):
        self.farm = Farm(seed=1)

    def test_start_conditions(self):
        f = self.farm
        self.assertEqual(f.coins, 100)
        self.assertEqual(len(f.fields), 5)
        self.assertEqual(len(f.pens), 3)
        self.assertEqual(f.seeds, {"wheat": 2})
        self.assertEqual([a.key for a in f.animals], ["chicken"])

    def test_failed_action_costs_nothing(self):
        coins = self.farm.coins
        self.assertFalse(self.farm.buy_seeds("strawberry", 1))
        self.assertEqual(self.farm.coins, coins)

    def test_full_crop_cycle_and_sale(self):
        f = self.farm
        f.plant("wheat", 2)
        for _ in range(Wheat.grow_days):
            f.water_all()
            f.night()
        self.assertTrue(f.harvest_all())
        self.assertEqual(f.barn.count("wheat"), 2 * Wheat.harvest_amount)
        coins = f.coins
        self.assertTrue(f.sell(["wheat"]))
        self.assertGreater(f.coins, coins)

    def test_animals_eat_wheat_if_no_feed(self):
        f = self.farm
        f.barn.put("wheat", 1)
        self.assertTrue(f.feed_all())
        self.assertEqual(f.barn.count("wheat"), 0)

    def test_upgrades_change_farm(self):
        f = self.farm
        f.coins = 10_000
        f.buy_upgrade("fields")
        f.buy_upgrade("pens")
        f.buy_upgrade("helper")
        self.assertEqual(len(f.fields), 6)
        self.assertEqual(len(f.pens), 4)
        self.assertEqual(f.actions_per_day, 4)
        self.assertEqual(f.level, 3)

    def test_save_and_load(self):
        f = self.farm
        f.plant("wheat", 1)
        f.barn.put(FEED_KEY, 7)
        copy = Farm.from_dict(f.to_dict())
        self.assertEqual(copy.to_dict(), f.to_dict())

    def test_win_condition(self):
        f = self.farm
        self.assertFalse(f.is_won())
        f.coins = Farm.GOAL_COINS
        self.assertFalse(f.is_won())        # денег хватает, но ферма не улучшена
        f.upgrades["fields"].level = Farm.GOAL_LEVEL
        self.assertTrue(f.is_won())


class GameTests(unittest.TestCase):
    def play(self, answers):
        answers = iter(answers)
        out = []
        game = Game(Farm(seed=2), Path(tempfile.gettempdir()) / "farm_test_save.json",
                    ask=lambda _: next(answers), say=out.append)
        try:
            game.run()
        except StopIteration:
            pass
        return game, "\n".join(out)

    def test_night_after_actions(self):
        # посадить 2 пшеницы, полить, купить 5 корма -> 3 действия -> ночь
        game, text = self.play(["2", "1", "2", "3", "6", "5"])
        self.assertEqual(game.farm.day, 2)
        self.assertIn("Наступает ночь", text)
        self.assertEqual(game.actions_done, 0)

    def test_info_commands_do_not_spend_actions(self):
        game, _ = self.play(["11", "12", "15"])
        self.assertEqual(game.actions_done, 0)
        self.assertEqual(game.farm.day, 1)


if __name__ == "__main__":
    unittest.main()
