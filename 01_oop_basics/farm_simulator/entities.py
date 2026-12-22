class Plant:
    def __init__(self, name, seed_price, days, amount, price):
        self.name = name
        self.seed_price = seed_price
        self.days = days
        self.amount = amount
        self.price = price
        self.age = 0
        self.watered = False
        self.dry_days = 0

    def is_ripe(self):
        return self.age >= self.days

    def is_dead(self):
        return self.dry_days >= 3

    def get_stage(self):
        if self.is_ripe():
            return "созрело"
        elif self.age == 0:
            return "семя"
        elif self.age < self.days / 2:
            return "росток"
        else:
            return "почти созрело"

    def water(self):
        self.watered = True

    def next_day(self):
        if self.is_ripe():
            return
        if self.watered:
            self.age = self.age + 1
            self.dry_days = 0
        else:
            self.dry_days = self.dry_days + 1
        self.watered = False

    def __str__(self):
        text = f"{self.name}: {self.get_stage()} ({self.age}/{self.days})"
        if not self.is_ripe():
            if self.watered:
                text = text + ", полито"
            else:
                text = text + ", не полито"
        return text


class Wheat(Plant):
    def __init__(self):
        super().__init__("Пшеница", 10, 3, 3, 9)


class Carrot(Plant):
    def __init__(self):
        super().__init__("Морковь", 18, 3, 4, 11)


class Potato(Plant):
    def __init__(self):
        super().__init__("Картошка", 25, 4, 5, 13)


class Corn(Plant):
    def __init__(self):
        super().__init__("Кукуруза", 40, 5, 4, 30)


class Pumpkin(Plant):
    def __init__(self):
        super().__init__("Тыква", 90, 6, 3, 110)


class Animal:
    def __init__(self, name, price, days, food, product, product_price):
        self.name = name
        self.price = price
        self.days = days
        self.food = food
        self.product = product
        self.product_price = product_price
        self.age = 0
        self.fed = False
        self.hungry_days = 0
        self.products = 0

    def is_adult(self):
        return self.age >= self.days

    def is_gone(self):
        return self.hungry_days >= 4

    def get_stage(self):
        if self.is_adult():
            return "взрослое"
        elif self.age < self.days / 2:
            return "детёныш"
        else:
            return "подросток"

    def feed(self):
        self.fed = True

    def next_day(self):
        if self.fed:
            self.hungry_days = 0
            if self.is_adult():
                self.products = self.products + 1
            else:
                self.age = self.age + 1
        else:
            self.hungry_days = self.hungry_days + 1
        self.fed = False

    def __str__(self):
        text = f"{self.name}: {self.get_stage()}"
        if self.is_adult():
            text = text + f", {self.product}: {self.products}"
        if self.fed:
            text = text + ", накормлено"
        else:
            text = text + ", не накормлено"
        return text


class Chicken(Animal):
    def __init__(self):
        super().__init__("Курица", 60, 2, 1, "Яйца", 10)


class Goat(Animal):
    def __init__(self):
        super().__init__("Коза", 260, 3, 2, "Козье молоко", 40)


class Sheep(Animal):
    def __init__(self):
        super().__init__("Овца", 380, 4, 2, "Шерсть", 65)


class Cow(Animal):
    def __init__(self):
        super().__init__("Корова", 800, 5, 3, "Молоко", 120)
