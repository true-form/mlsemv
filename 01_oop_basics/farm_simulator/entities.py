"""Живые объекты фермы: растения и животные.

Иерархия классов:

    Growable (абстрактный: всё, что растёт по дням и проходит стадии)
    ├── Crop   (культура на поле)  → Wheat, Corn, Potato, Carrot, Pumpkin, Strawberry
    └── Animal (животное в загоне) → Chicken, Rabbit, Goat, Sheep, Pig, Cow

Каждый конкретный вид задаётся только классовыми атрибутами (цена, время роста и т.д.).
Новые виды автоматически попадают в каталог через __init_subclass__,
поэтому чтобы добавить, например, гуся, достаточно описать ещё один подкласс.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class Growable(ABC):
    """Объект, который взрослеет/созревает с каждым днём."""

    key: str = ""          # служебное имя для сохранений и каталога
    title: str = ""        # название для игрока
    grow_days: int = 1     # сколько «удачных» ночей нужно до взрослой стадии
    STAGES: tuple[str, ...] = ()

    def __init__(self, days_grown: int = 0):
        self.days_grown = days_grown

    @property
    def is_mature(self) -> bool:
        return self.days_grown >= self.grow_days

    @property
    def stage(self) -> str:
        """Название текущей стадии взросления/созревания."""
        if self.is_mature:
            return self.STAGES[-1]
        index = self.days_grown * (len(self.STAGES) - 1) // self.grow_days
        return self.STAGES[index]

    @property
    def progress(self) -> str:
        return f"{min(self.days_grown, self.grow_days)}/{self.grow_days} дн."

    def _grow(self) -> None:
        if not self.is_mature:
            self.days_grown += 1

    @abstractmethod
    def night(self) -> str | None:
        """Что происходит с объектом за ночь. Возвращает сообщение для журнала или None."""

    @abstractmethod
    def describe(self) -> str:
        """Строка состояния для экрана фермы."""

    @abstractmethod
    def state(self) -> dict:
        """Состояние объекта для сохранения в JSON."""


# --------------------------------------------------------------------------- растения
class Crop(Growable):
    catalog: dict[str, type[Crop]] = {}

    STAGES = ("семя", "росток", "цветёт", "созрело")
    DRY_LIMIT = 3          # столько ночей подряд без полива — и растение засыхает
    ROT_LIMIT = 3          # столько ночей созревший урожай может ждать сбора

    seed_price: int = 0
    harvest_amount: int = 1
    base_price: int = 0    # базовая цена продажи одной единицы урожая

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.key:
            Crop.catalog[cls.key] = cls

    def __init__(self, days_grown: int = 0, watered: bool = False,
                 dry_days: int = 0, ripe_days: int = 0):
        super().__init__(days_grown)
        self.watered = watered
        self.dry_days = dry_days
        self.ripe_days = ripe_days

    @property
    def withered(self) -> bool:
        return self.dry_days >= self.DRY_LIMIT

    @property
    def rotten(self) -> bool:
        return self.ripe_days > self.ROT_LIMIT

    @property
    def dead(self) -> bool:
        return self.withered or self.rotten

    @property
    def needs_water(self) -> bool:
        return not (self.dead or self.is_mature or self.watered)

    @property
    def ready(self) -> bool:
        return self.is_mature and not self.dead

    def water(self) -> bool:
        if not self.needs_water:
            return False
        self.watered = True
        return True

    def harvest(self) -> int:
        return self.harvest_amount if self.ready else 0

    def night(self) -> str | None:
        message = None
        if self.is_mature:
            self.ripe_days += 1
            if self.rotten:
                message = f"{self.title}: урожай перезрел и сгнил на поле."
        elif self.watered:
            self._grow()
            self.dry_days = 0
            if self.is_mature:
                message = f"{self.title} созрела — можно собирать урожай!"
        else:
            self.dry_days += 1
            if self.withered:
                message = f"{self.title} засохла без воды."
        self.watered = False
        return message

    def describe(self) -> str:
        if self.withered:
            return f"{self.title}: засохла"
        if self.rotten:
            return f"{self.title}: сгнила"
        if self.is_mature:
            left = self.ROT_LIMIT - self.ripe_days
            return f"{self.title}: СОЗРЕЛА, {self.harvest_amount} шт. (сгниёт через {left + 1} дн.)"
        water = "полито" if self.watered else f"НУЖЕН ПОЛИВ (сухих дней: {self.dry_days})"
        return f"{self.title}: {self.stage}, {self.progress}, {water}"

    def state(self) -> dict:
        return {"key": self.key, "days_grown": self.days_grown, "watered": self.watered,
                "dry_days": self.dry_days, "ripe_days": self.ripe_days}

    @classmethod
    def restore(cls, data: dict) -> Crop:
        data = dict(data)
        return Crop.catalog[data.pop("key")](**data)


class Wheat(Crop):
    key, title = "wheat", "Пшеница"
    grow_days, seed_price, harvest_amount, base_price = 3, 10, 3, 9


class Carrot(Crop):
    key, title = "carrot", "Морковь"
    grow_days, seed_price, harvest_amount, base_price = 3, 18, 4, 11


class Potato(Crop):
    key, title = "potato", "Картофель"
    grow_days, seed_price, harvest_amount, base_price = 4, 25, 5, 13


class Corn(Crop):
    key, title = "corn", "Кукуруза"
    grow_days, seed_price, harvest_amount, base_price = 5, 40, 4, 30


class Pumpkin(Crop):
    key, title = "pumpkin", "Тыква"
    grow_days, seed_price, harvest_amount, base_price = 6, 90, 3, 110


class Strawberry(Crop):
    key, title = "strawberry", "Клубника"
    grow_days, seed_price, harvest_amount, base_price = 5, 150, 6, 85


# --------------------------------------------------------------------------- животные
class Animal(Growable):
    catalog: dict[str, type[Animal]] = {}

    STAGES = ("детёныш", "подросток", "взрослое")
    HUNGER_LIMIT = 4       # столько ночей подряд без еды — и животное убегает с фермы
    MAX_STOCK = 3          # сколько готовой продукции животное может «накопить»

    price: int = 0
    feed_need: int = 1     # единиц корма в день
    product_key: str = ""
    product_title: str = ""
    product_price: int = 0
    product_every: int = 1  # продукция раз в N сытых дней (у взрослого животного)
    small: bool = False     # мелкое животное (на него может напасть лиса)

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if cls.key:
            Animal.catalog[cls.key] = cls

    def __init__(self, nickname: str = "", days_grown: int = 0, fed: bool = False,
                 hungry_days: int = 0, cycle: int = 0, stock: int = 0):
        super().__init__(days_grown)
        self.nickname = nickname or self.title
        self.fed = fed
        self.hungry_days = hungry_days
        self.cycle = cycle
        self.stock = stock

    @classmethod
    def adult(cls, nickname: str = "") -> Animal:
        return cls(nickname, days_grown=cls.grow_days)

    @property
    def ran_away(self) -> bool:
        return self.hungry_days >= self.HUNGER_LIMIT

    def collect(self) -> int:
        amount, self.stock = self.stock, 0
        return amount

    def night(self) -> str | None:
        if not self.fed:
            self.hungry_days += 1
            if self.ran_away:
                return f"{self.nickname} ({self.title.lower()}) убежала с фермы от голода!"
            if self.hungry_days >= 2:
                return f"{self.nickname} голодает уже {self.hungry_days} дн."
            return None
        self.fed = False
        self.hungry_days = 0
        if not self.is_mature:
            self._grow()
            if self.is_mature:
                return f"{self.nickname} выросла и начнёт давать «{self.product_title}»."
            return None
        self.cycle += 1
        if self.cycle >= self.product_every:
            self.cycle = 0
            self.stock = min(self.MAX_STOCK, self.stock + 1)
        return None

    def describe(self) -> str:
        food = "сыта" if self.fed else (f"ГОЛОДНА ({self.hungry_days} дн.)" if self.hungry_days else "ждёт корм")
        if self.is_mature:
            info = f"{self.product_title}: готово {self.stock}"
        else:
            info = f"{self.stage}, {self.progress}"
        return f"{self.nickname} [{self.title}] — {info}; {food}"

    def state(self) -> dict:
        return {"key": self.key, "nickname": self.nickname, "days_grown": self.days_grown,
                "fed": self.fed, "hungry_days": self.hungry_days, "cycle": self.cycle,
                "stock": self.stock}

    @classmethod
    def restore(cls, data: dict) -> Animal:
        data = dict(data)
        return Animal.catalog[data.pop("key")](**data)


class Chicken(Animal):
    key, title, price, grow_days, feed_need = "chicken", "Курица", 60, 2, 1
    product_key, product_title, product_price, product_every = "egg", "Яйца", 10, 1
    small = True


class Rabbit(Animal):
    key, title, price, grow_days, feed_need = "rabbit", "Кролик", 110, 3, 1
    product_key, product_title, product_price, product_every = "fluff", "Пух", 50, 2
    small = True


class Goat(Animal):
    key, title, price, grow_days, feed_need = "goat", "Коза", 260, 3, 2
    product_key, product_title, product_price, product_every = "goat_milk", "Козье молоко", 40, 1


class Sheep(Animal):
    key, title, price, grow_days, feed_need = "sheep", "Овца", 380, 4, 2
    product_key, product_title, product_price, product_every = "wool", "Шерсть", 130, 2


class Pig(Animal):
    key, title, price, grow_days, feed_need = "pig", "Свинья", 550, 4, 3
    product_key, product_title, product_price, product_every = "truffle", "Трюфели", 240, 2


class Cow(Animal):
    key, title, price, grow_days, feed_need = "cow", "Корова", 800, 5, 3
    product_key, product_title, product_price, product_every = "milk", "Молоко", 120, 1
