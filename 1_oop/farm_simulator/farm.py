"""Хозяйство фермера: склад, рынок, улучшения и сама ферма."""
from __future__ import annotations

import random
from dataclasses import dataclass

from entities import Animal, Chicken, Crop, Wheat

FEED_KEY = "feed"
FEED_TITLE = "Корм"


@dataclass
class Result:
    """Итог действия фермера. ok=False — действие не выполнено и ход не тратится."""
    ok: bool
    message: str

    def __bool__(self):
        return self.ok


# --------------------------------------------------------------------------- склад
class Barn:
    """Склад урожая, продукции и корма с ограниченной вместимостью."""

    def __init__(self, capacity: int = 60, items: dict[str, int] | None = None):
        self.capacity = capacity
        self.items: dict[str, int] = {k: v for k, v in (items or {}).items() if v > 0}

    @property
    def used(self) -> int:
        return sum(self.items.values())

    @property
    def free(self) -> int:
        return self.capacity - self.used

    def count(self, key: str) -> int:
        return self.items.get(key, 0)

    def put(self, key: str, qty: int) -> int:
        """Кладёт сколько поместится, возвращает фактически положенное количество."""
        qty = max(0, min(qty, self.free))
        if qty:
            self.items[key] = self.items.get(key, 0) + qty
        return qty

    def take(self, key: str, qty: int) -> int:
        """Забирает до qty штук, возвращает сколько удалось забрать."""
        qty = max(0, min(qty, self.count(key)))
        if qty:
            self.items[key] -= qty
            if self.items[key] == 0:
                del self.items[key]
        return qty


# --------------------------------------------------------------------------- рынок
class Market:
    """Рынок: каждый день цены продажи немного меняются."""

    FEED_PRICE = 3
    FEED_FROM_HARVEST = {"wheat": 1, "corn": 2}   # урожай, которым можно кормить, и его «питательность»

    def __init__(self, rng: random.Random):
        self.rng = rng
        self.fair = False
        self.multipliers: dict[str, float] = {}
        self.new_day()

    @staticmethod
    def goods() -> dict[str, tuple[str, int]]:
        """Все товары, которые можно продать: ключ -> (название, базовая цена)."""
        goods = {key: (cls.title, cls.base_price) for key, cls in Crop.catalog.items()}
        for cls in Animal.catalog.values():
            goods[cls.product_key] = (cls.product_title, cls.product_price)
        goods[FEED_KEY] = (FEED_TITLE, 1)
        return goods

    @classmethod
    def title(cls, key: str) -> str:
        return cls.goods()[key][0]

    def new_day(self, fair: bool = False) -> None:
        self.fair = fair
        self.multipliers = {key: round(self.rng.uniform(0.8, 1.25), 2) for key in self.goods()}

    def price(self, key: str) -> int:
        base = self.goods()[key][1]
        k = self.multipliers.get(key, 1.0) * (1.5 if self.fair else 1.0)
        return max(1, round(base * k))

    def trend(self, key: str) -> str:
        diff = self.price(key) / self.goods()[key][1] - 1
        return f"{diff:+.0%}"


# --------------------------------------------------------------------------- улучшения
class Upgrade:
    """Улучшение фермы. Цена растёт с каждым купленным уровнем."""

    catalog: dict[str, type[Upgrade]] = {}

    key = ""
    title = ""
    description = ""
    base_cost = 0
    growth = 1.0
    max_level = 1

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Upgrade.catalog[cls.key] = cls

    def __init__(self, level: int = 0):
        self.level = level

    @property
    def maxed(self) -> bool:
        return self.level >= self.max_level

    @property
    def cost(self) -> int:
        return int(round(self.base_cost * self.growth ** self.level, -1))

    def apply(self, farm: Farm) -> None:
        """Что меняется на ферме при покупке уровня (по умолчанию — только сам уровень)."""


class MoreFields(Upgrade):
    key, title = "fields", "Новое поле"
    description = "+1 поле для посадки"
    base_cost, growth, max_level = 120, 1.15, 25

    def apply(self, farm):
        farm.fields.append(None)


class MorePens(Upgrade):
    key, title = "pens", "Новое место в загоне"
    description = "+1 место для животного"
    base_cost, growth, max_level = 200, 1.2, 17

    def apply(self, farm):
        farm.pens.append(None)


class BiggerBarn(Upgrade):
    key, title = "barn", "Расширение склада"
    description = "+60 мест на складе"
    base_cost, growth, max_level = 150, 1.5, 8

    def apply(self, farm):
        farm.barn.capacity += 60


class Helper(Upgrade):
    key, title = "helper", "Нанять помощника"
    description = "+1 действие в день"
    base_cost, growth, max_level = 700, 3.0, 3


class Irrigation(Upgrade):
    key, title = "irrigation", "Автополив"
    description = "все грядки поливаются сами каждую ночь"
    base_cost = 2500


class AutoFeeder(Upgrade):
    key, title = "feeder", "Автокормушка"
    description = "ночью сама кормит животных кормом со склада"
    base_cost = 3000


class Dog(Upgrade):
    key, title = "dog", "Сторожевая собака"
    description = "защищает кур и кроликов от лисы"
    base_cost = 400


# --------------------------------------------------------------------------- ферма
class Farm:
    START_COINS = 100
    START_FIELDS = 5
    START_PENS = 3
    BASE_ACTIONS = 3
    GOAL_COINS = 100_000
    GOAL_LEVEL = 20

    def __init__(self, seed: int | None = None):
        self.rng = random.Random(seed)
        self.day = 1
        self.coins = self.START_COINS
        self.fields: list[Crop | None] = [None] * self.START_FIELDS
        self.pens: list[Animal | None] = [None] * self.START_PENS
        self.pens[0] = Chicken.adult("Пеструшка")
        self.seeds: dict[str, int] = {Wheat.key: 2}
        self.barn = Barn()
        self.market = Market(self.rng)
        self.upgrades: dict[str, Upgrade] = {key: cls() for key, cls in Upgrade.catalog.items()}
        self.born_counter = 1

    # ----- общая информация
    @property
    def actions_per_day(self) -> int:
        return self.BASE_ACTIONS + self.upgrades["helper"].level

    @property
    def level(self) -> int:
        """Уровень фермы — сумма уровней всех улучшений."""
        return sum(u.level for u in self.upgrades.values())

    @property
    def crops(self) -> list[Crop]:
        return [c for c in self.fields if c is not None]

    @property
    def animals(self) -> list[Animal]:
        return [a for a in self.pens if a is not None]

    def is_won(self) -> bool:
        return self.coins >= self.GOAL_COINS and self.level >= self.GOAL_LEVEL

    def is_bankrupt(self) -> bool:
        """Продолжать нечем: нет денег, семян, растений, животных и товаров на продажу."""
        cheapest = min(cls.seed_price for cls in Crop.catalog.values())
        return (self.coins < cheapest and not any(self.seeds.values()) and not self.crops
                and not self.animals and self.barn.used == 0)

    def _pay(self, amount: int) -> bool:
        if amount > self.coins:
            return False
        self.coins -= amount
        return True

    # ----- покупки
    def buy_seeds(self, key: str, qty: int) -> Result:
        crop = Crop.catalog[key]
        total = crop.seed_price * qty
        if qty <= 0:
            return Result(False, "Количество должно быть больше нуля.")
        if not self._pay(total):
            return Result(False, f"Не хватает денег: нужно {total}, есть {self.coins}.")
        self.seeds[key] = self.seeds.get(key, 0) + qty
        return Result(True, f"Куплено семян «{crop.title}»: {qty} шт. за {total} мон.")

    def buy_animal(self, key: str) -> Result:
        cls = Animal.catalog[key]
        if None not in self.pens:
            return Result(False, "В загоне нет свободных мест — купите улучшение.")
        if not self._pay(cls.price):
            return Result(False, f"Не хватает денег: {cls.title} стоит {cls.price}.")
        self.born_counter += 1
        self.pens[self.pens.index(None)] = cls(f"{cls.title} №{self.born_counter}")
        return Result(True, f"Куплено: {cls.title.lower()} (детёныш) за {cls.price} мон.")

    def buy_feed(self, qty: int) -> Result:
        if qty <= 0:
            return Result(False, "Количество должно быть больше нуля.")
        if qty > self.barn.free:
            return Result(False, f"На складе свободно только {self.barn.free} мест.")
        total = qty * Market.FEED_PRICE
        if not self._pay(total):
            return Result(False, f"Не хватает денег: нужно {total}, есть {self.coins}.")
        self.barn.put(FEED_KEY, qty)
        return Result(True, f"Куплено {qty} ед. корма за {total} мон.")

    def buy_upgrade(self, key: str) -> Result:
        upgrade = self.upgrades[key]
        if upgrade.maxed:
            return Result(False, f"«{upgrade.title}» уже на максимальном уровне.")
        cost = upgrade.cost
        if not self._pay(cost):
            return Result(False, f"Не хватает денег: нужно {cost}, есть {self.coins}.")
        upgrade.level += 1
        upgrade.apply(self)
        return Result(True, f"Улучшение «{upgrade.title}» куплено за {cost} мон. Уровень фермы: {self.level}.")

    # ----- работа на полях
    def plant(self, key: str, qty: int) -> Result:
        crop = Crop.catalog[key]
        empty = [i for i, c in enumerate(self.fields) if c is None]
        qty = min(qty, self.seeds.get(key, 0), len(empty))
        if qty <= 0:
            return Result(False, "Нет семян этого вида или свободных полей.")
        for i in empty[:qty]:
            self.fields[i] = crop()
        self.seeds[key] -= qty
        return Result(True, f"Посажено «{crop.title}»: {qty} поле(й).")

    def water_all(self) -> Result:
        watered = sum(crop.water() for crop in self.crops)
        if not watered:
            return Result(False, "Поливать нечего.")
        return Result(True, f"Полито грядок: {watered}.")

    def harvest_all(self) -> Result:
        collected: dict[str, int] = {}
        left_in_field = 0
        for i, crop in enumerate(self.fields):
            if crop is None or not crop.ready:
                continue
            if self.barn.free < crop.harvest_amount:
                left_in_field += 1
                continue
            collected[crop.key] = collected.get(crop.key, 0) + self.barn.put(crop.key, crop.harvest())
            self.fields[i] = None
        if not collected:
            reason = "склад переполнен" if left_in_field else "созревшего урожая нет"
            return Result(False, f"Собрать ничего не удалось: {reason}.")
        text = ", ".join(f"{Market.title(k)} ×{n}" for k, n in collected.items())
        if left_in_field:
            text += f". Не поместилось на склад: {left_in_field} поле(й)"
        return Result(True, f"Собран урожай: {text}.")

    # ----- работа с животными
    def _take_feed(self, need: int) -> int:
        """Берёт со склада корм; если его не хватает — пшеницу и кукурузу."""
        got = self.barn.take(FEED_KEY, need)
        for key, value in Market.FEED_FROM_HARVEST.items():
            while got < need and self.barn.take(key, 1):
                got += value
        return got

    def feed_all(self) -> Result:
        hungry = [a for a in self.animals if not a.fed]
        if not hungry:
            return Result(False, "Все животные уже сыты (или их нет).")
        fed = 0
        for animal in hungry:
            got = self._take_feed(animal.feed_need)
            if got < animal.feed_need:
                self.barn.put(FEED_KEY, got)        # неполную порцию возвращаем на склад
                break
            animal.fed = True
            fed += 1
        if not fed:
            return Result(False, "Нет корма! Купите корм или вырастите пшеницу/кукурузу.")
        rest = len(hungry) - fed
        tail = f" Не хватило корма для {rest}." if rest else ""
        return Result(True, f"Накормлено животных: {fed}.{tail}")

    def collect_products(self) -> Result:
        collected: dict[str, int] = {}
        for animal in self.animals:
            if animal.stock and self.barn.free >= animal.stock:
                collected[animal.product_key] = collected.get(animal.product_key, 0) + \
                    self.barn.put(animal.product_key, animal.collect())
        if not collected:
            return Result(False, "Продукции нет (или склад переполнен).")
        text = ", ".join(f"{Market.title(k)} ×{n}" for k, n in collected.items())
        return Result(True, f"Собрано: {text}.")

    # ----- торговля
    def sell(self, keys: list[str]) -> Result:
        earned, parts = 0, []
        for key in keys:
            qty = self.barn.take(key, self.barn.count(key))
            if qty:
                money = qty * self.market.price(key)
                earned += money
                parts.append(f"{Market.title(key)} ×{qty} = {money}")
        if not earned:
            return Result(False, "Продавать нечего.")
        self.coins += earned
        return Result(True, "Продано: " + "; ".join(parts) + f". Выручка: {earned} мон.")

    # ----- смена дня и ночи
    def night(self) -> list[str]:
        """Ночь: случайное событие, автоматика, рост растений и животных, новые цены."""
        log: list[str] = []

        rain = self.rng.random() < 0.15
        if rain:
            log.append("Ночью прошёл дождь — все грядки политы.")
        if rain or self.upgrades["irrigation"].level:
            for crop in self.crops:
                crop.water()
        if self.upgrades["feeder"].level and any(not a.fed for a in self.animals):
            result = self.feed_all()
            log.append("Автокормушка: " + result.message)

        small = [i for i, a in enumerate(self.pens) if a is not None and a.small]
        if small and self.rng.random() < 0.05:
            if self.upgrades["dog"].level:
                log.append("К ферме подбиралась лиса, но собака её прогнала.")
            else:
                victim = self.pens[self.rng.choice(small)]
                self.pens[self.pens.index(victim)] = None
                log.append(f"Лиса утащила: {victim.nickname}! Сторожевая собака помогла бы.")

        for i, crop in enumerate(self.fields):
            if crop is None:
                continue
            message = crop.night()
            if message:
                log.append(message)
            if crop.dead:
                self.fields[i] = None          # погибшее растение убираем, поле освобождается
        for i, animal in enumerate(self.pens):
            if animal is None:
                continue
            message = animal.night()
            if message:
                log.append(message)
            if animal.ran_away:
                self.pens[i] = None

        fair = self.rng.random() < 0.08
        self.market.new_day(fair)
        if fair:
            log.append("Завтра в городе ярмарка: все цены продажи выше в 1.5 раза!")
        self.day += 1
        return log

    # ----- сохранение
    def to_dict(self) -> dict:
        return {
            "day": self.day, "coins": self.coins, "born_counter": self.born_counter,
            "fields": [c.state() if c else None for c in self.fields],
            "pens": [a.state() if a else None for a in self.pens],
            "seeds": self.seeds,
            "barn": {"capacity": self.barn.capacity, "items": self.barn.items},
            "upgrades": {k: u.level for k, u in self.upgrades.items()},
        }

    @classmethod
    def from_dict(cls, data: dict, seed: int | None = None) -> Farm:
        farm = cls(seed)
        farm.day = data["day"]
        farm.coins = data["coins"]
        farm.born_counter = data["born_counter"]
        farm.fields = [Crop.restore(c) if c else None for c in data["fields"]]
        farm.pens = [Animal.restore(a) if a else None for a in data["pens"]]
        farm.seeds = dict(data["seeds"])
        farm.barn = Barn(data["barn"]["capacity"], data["barn"]["items"])
        for key, level in data["upgrades"].items():
            farm.upgrades[key].level = level
        return farm
