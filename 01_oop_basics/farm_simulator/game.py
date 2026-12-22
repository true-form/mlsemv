"""Консольный интерфейс игры: меню, смена дня и ночи, сохранение."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from entities import Animal, Crop
from farm import FEED_KEY, Farm, Market, Result

LINE = "-" * 64


@dataclass
class Command:
    """Пункт меню. work=True — это работа фермера, она тратит одно действие дня."""
    title: str
    handler: Callable[[], Result | None]
    work: bool


class QuitGame(Exception):
    pass


class Game:
    def __init__(self, farm: Farm, save_path: Path,
                 ask: Callable[[str], str] = input, say: Callable[[str], None] = print):
        self.farm = farm
        self.save_path = save_path
        self.ask = ask
        self.say = say
        self.actions_done = 0
        self.goal_announced = farm.is_won()
        self.commands = [
            Command("Купить семена", self.cmd_buy_seeds, True),
            Command("Посадить семена", self.cmd_plant, True),
            Command("Полить растения", self.farm.water_all, True),
            Command("Собрать урожай", self.farm.harvest_all, True),
            Command("Купить животное", self.cmd_buy_animal, True),
            Command("Купить корм", self.cmd_buy_feed, True),
            Command("Покормить животных", self.farm.feed_all, True),
            Command("Собрать продукцию животных", self.farm.collect_products, True),
            Command("Продать товары", self.cmd_sell, True),
            Command("Улучшить ферму", self.cmd_upgrade, True),
            Command("Осмотреть ферму", self.cmd_show_farm, False),
            Command("Цены на рынке", self.cmd_show_prices, False),
            Command("Лечь спать (закончить день)", self.cmd_sleep, False),
            Command("Сохранить игру", self.cmd_save, False),
            Command("Правила игры", self.cmd_help, False),
        ]

    # ------------------------------------------------------------------ ввод
    def choose(self, title: str, options: list[tuple[str, object]]):
        """Показывает список вариантов и возвращает выбранное значение (None — отмена)."""
        self.say(f"\n{title}")
        for i, (label, _) in enumerate(options, 1):
            self.say(f"  {i:>2}. {label}")
        self.say("   0. Назад")
        number = self.ask_int("Ваш выбор: ", 0, len(options))
        return None if not number else options[number - 1][1]

    def ask_int(self, prompt: str, low: int, high: int) -> int | None:
        while True:
            raw = self.ask(prompt).strip()
            if raw in ("", "0") and low <= 0:
                return 0 if raw == "0" else None
            if raw.isdigit() and low <= int(raw) <= high:
                return int(raw)
            self.say(f"Введите число от {low} до {high}.")

    # ------------------------------------------------------------------ работа
    def cmd_buy_seeds(self):
        options = [(f"{c.title:<10} {c.seed_price:>4} мон./шт. | созревает {c.grow_days} дн., "
                    f"урожай {c.harvest_amount} шт. по ~{c.base_price} мон.", c.key)
                   for c in Crop.catalog.values()]
        key = self.choose(f"Семена (у вас {self.farm.coins} мон.):", options)
        if key is None:
            return None
        price = Crop.catalog[key].seed_price
        top = max(1, self.farm.coins // price)
        qty = self.ask_int(f"Сколько купить (1–{top}, 0 — отмена): ", 0, top)
        return self.farm.buy_seeds(key, qty) if qty else None

    def cmd_plant(self):
        stock = [(f"{Crop.catalog[k].title} — {n} шт.", k) for k, n in self.farm.seeds.items() if n > 0]
        empty = self.farm.fields.count(None)
        if not stock:
            return Result(False, "Семян нет — сначала купите их.")
        if not empty:
            return Result(False, "Свободных полей нет.")
        key = self.choose(f"Что посадить? Свободных полей: {empty}", stock)
        if key is None:
            return None
        top = min(empty, self.farm.seeds[key])
        qty = self.ask_int(f"На сколько полей (1–{top}, 0 — отмена): ", 0, top)
        return self.farm.plant(key, qty) if qty else None

    def cmd_buy_animal(self):
        options = [(f"{a.title:<8} {a.price:>4} мон. | взрослеет {a.grow_days} дн., ест {a.feed_need} корма/день, "
                    f"{a.product_title.lower()} раз в {a.product_every} дн. по ~{a.product_price} мон.", a.key)
                   for a in Animal.catalog.values()]
        free = self.farm.pens.count(None)
        key = self.choose(f"Животные (свободных мест в загоне: {free}, у вас {self.farm.coins} мон.):", options)
        return None if key is None else self.farm.buy_animal(key)

    def cmd_buy_feed(self):
        need = sum(a.feed_need for a in self.farm.animals)
        top = max(0, min(self.farm.barn.free, self.farm.coins // Market.FEED_PRICE))
        if top == 0:
            return Result(False, "Не хватает денег или места на складе.")
        self.say(f"\nКорм стоит {Market.FEED_PRICE} мон. за единицу. Животным нужно {need} ед. в день, "
                 f"на складе {self.farm.barn.count(FEED_KEY)} ед.")
        self.say("Кормить можно и урожаем: пшеница = 1 ед., кукуруза = 2 ед.")
        qty = self.ask_int(f"Сколько купить (1–{top}, 0 — отмена): ", 0, top)
        return self.farm.buy_feed(qty) if qty else None

    def cmd_sell(self):
        barn = self.farm.barn
        if not barn.items:
            return Result(False, "Склад пуст.")
        market = self.farm.market
        options = [(f"{Market.title(k):<14} {n:>4} шт. × {market.price(k):>4} = {n * market.price(k):>6} мон.", [k])
                   for k, n in barn.items.items()]
        sellable = [k for k in barn.items if k != FEED_KEY]
        if sellable:
            total = sum(barn.count(k) * market.price(k) for k in sellable)
            options.insert(0, (f"Продать всё, кроме корма — {total} мон.", sellable))
        keys = self.choose("Что продать?", options)
        return None if keys is None else self.farm.sell(keys)

    def cmd_upgrade(self):
        options = []
        for key, u in self.farm.upgrades.items():
            if u.maxed:
                continue
            options.append((f"{u.title:<22} {u.cost:>6} мон. | {u.description} (ур. {u.level}/{u.max_level})", key))
        if not options:
            return Result(False, "Все улучшения куплены!")
        key = self.choose(f"Улучшения (у вас {self.farm.coins} мон., уровень фермы {self.farm.level}):", options)
        return None if key is None else self.farm.buy_upgrade(key)

    # ------------------------------------------------------------------ без траты действий
    def cmd_show_farm(self):
        f = self.farm
        self.say(f"\n{LINE}\nПОЛЯ ({len(f.fields)}):")
        for i, crop in enumerate(f.fields, 1):
            self.say(f"  {i:>2}. {crop.describe() if crop else 'пусто'}")
        self.say(f"\nЗАГОН ({len(f.pens)} мест):")
        for i, animal in enumerate(f.pens, 1):
            self.say(f"  {i:>2}. {animal.describe() if animal else 'свободно'}")
        seeds = ", ".join(f"{Crop.catalog[k].title} ×{n}" for k, n in f.seeds.items() if n) or "нет"
        self.say(f"\nСЕМЕНА: {seeds}")
        goods = ", ".join(f"{Market.title(k)} ×{n}" for k, n in f.barn.items.items()) or "пусто"
        self.say(f"СКЛАД ({f.barn.used}/{f.barn.capacity}): {goods}")
        built = [f"{u.title} ({u.level})" for u in f.upgrades.values() if u.level]
        self.say(f"УЛУЧШЕНИЯ: {', '.join(built) or 'нет'}\n{LINE}")

    def cmd_show_prices(self):
        m = self.farm.market
        self.say(f"\nЦены сегодня{' (ЯРМАРКА!)' if m.fair else ''}:")
        for key, (title, base) in Market.goods().items():
            if key != FEED_KEY:
                self.say(f"  {title:<14} {m.price(key):>4} мон.  ({m.trend(key)} к обычной цене {base})")

    def cmd_sleep(self):
        self.night()

    def cmd_save(self):
        self.save_path.write_text(json.dumps(self.state(), ensure_ascii=False, indent=2), encoding="utf-8")
        self.say(f"Игра сохранена в {self.save_path.name}.")

    def cmd_help(self):
        f = self.farm
        goal = f"{f.GOAL_COINS:,}".replace(",", " ")
        self.say(f"""
{LINE}
ЦЕЛЬ: заработать {goal} монет и поднять уровень фермы до {f.GOAL_LEVEL}.
Уровень фермы — это сумма уровней всех купленных улучшений.

* За день фермер успевает {f.actions_per_day} действия (помощники добавляют действия).
  Когда действия кончаются, наступает ночь. Осмотр фермы, цены, сохранение
  и справка действий не тратят.
* Растения растут только в те ночи, когда грядка полита. Три ночи без воды —
  растение засыхает. Созревший урожай нужно собрать, иначе через несколько
  дней он сгниёт.
* Животные растут и дают продукцию только сытыми. Корм покупается на рынке,
  а ещё животные едят пшеницу и кукурузу со склада. Голодное несколько дней
  животное убегает.
* Цены на рынке меняются каждый день, иногда бывает ярмарка.
* Ночью может пойти дождь (полив бесплатно) или прийти лиса (за курами и кроликами).
{LINE}""")

    # ------------------------------------------------------------------ день и ночь
    def night(self):
        self.say(f"\n{'=' * 64}\nНаступает ночь. Фермер ложится спать...")
        for line in self.farm.night() or ["Ночь прошла спокойно."]:
            self.say(f"  * {line}")
        self.actions_done = 0
        self.say(f"Наступил день {self.farm.day}. Доброе утро!\n{'=' * 64}")

    def header(self) -> str:
        f = self.farm
        return (f"\nДень {f.day} | действие {self.actions_done + 1} из {f.actions_per_day} | "
                f"{f.coins} мон. | уровень фермы {f.level}/{f.GOAL_LEVEL} | цель {f.GOAL_COINS} мон.")

    def show_menu(self):
        self.say(self.header())
        numbered = [f"{i:>2}. {cmd.title}" for i, cmd in enumerate(self.commands, 1)]
        work = [line for line, cmd in zip(numbered, self.commands) if cmd.work]
        free = [line for line, cmd in zip(numbered, self.commands) if not cmd.work] + [" 0. Выйти из игры"]
        self.say(f"  {'РАБОТА (тратит действие)':<34}  БЕЗ ТРАТЫ ДЕЙСТВИЙ")
        for i in range(max(len(work), len(free))):
            left = work[i] if i < len(work) else ""
            right = free[i] if i < len(free) else ""
            self.say(f"  {left:<34}  {right}".rstrip())

    def step(self) -> None:
        """Один выбор игрока в главном меню."""
        self.show_menu()
        number = self.ask_int("Что будем делать? ", 0, len(self.commands))
        if number is None:
            return
        if number == 0:
            raise QuitGame
        cmd = self.commands[number - 1]
        result = cmd.handler()
        if result is None:
            return
        self.say(("OK: " if result.ok else "Не получилось: ") + result.message)
        if result.ok and cmd.work:
            self.actions_done += 1
            if self.actions_done >= self.farm.actions_per_day:
                self.say("Фермер устал — на сегодня все дела сделаны.")
                self.night()

    def check_end(self) -> bool:
        """Проверка победы и банкротства. True — игра окончена."""
        f = self.farm
        if f.is_won() and not self.goal_announced:
            self.goal_announced = True
            self.say(f"\n{'*' * 64}\nПОБЕДА! За {f.day} дн. вы заработали {f.coins} монет "
                     f"и подняли ферму до {f.level} уровня!\n{'*' * 64}")
            return self.ask("Продолжить играть? (д/н): ").strip().lower() not in ("д", "да", "y", "yes")
        if f.is_bankrupt():
            self.say("\nДеньги кончились, а на ферме не осталось ничего, что можно продать или вырастить. "
                     "Игра окончена.")
            return True
        return False

    def run(self) -> None:
        self.say(f"Добро пожаловать на ферму! Цель — {self.farm.GOAL_COINS} монет "
                 f"и {self.farm.GOAL_LEVEL}-й уровень фермы. Пункт «Правила игры» расскажет подробности.")
        try:
            while not self.check_end():
                self.step()
        except QuitGame:
            if self.ask("Сохранить игру перед выходом? (д/н): ").strip().lower() in ("д", "да", "y", "yes"):
                self.cmd_save()
        except (EOFError, KeyboardInterrupt):
            self.say("\nИгра прервана.")
        self.say("До встречи на ферме!")

    # ------------------------------------------------------------------ сохранение
    def state(self) -> dict:
        return {"farm": self.farm.to_dict(), "actions_done": self.actions_done}

    @classmethod
    def load(cls, save_path: Path, **kwargs) -> Game:
        data = json.loads(save_path.read_text(encoding="utf-8"))
        game = cls(Farm.from_dict(data["farm"]), save_path, **kwargs)
        game.actions_done = data["actions_done"]
        return game
