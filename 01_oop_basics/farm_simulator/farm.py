import random

from entities import Wheat, Carrot, Potato, Corn, Pumpkin, Chicken, Goat, Sheep, Cow

PLANTS = [Wheat, Carrot, Potato, Corn, Pumpkin]
ANIMALS = [Chicken, Goat, Sheep, Cow]
FOOD_PRICE = 3
GOAL = 100000
GOAL_LEVEL = 20


class Farm:
    def __init__(self):
        self.money = 100
        self.day = 1
        self.level = 0
        self.max_actions = 3
        self.max_fields = 5
        self.max_animals = 3
        self.plants = []
        self.animals = []
        self.seeds = {"Пшеница": 2}
        self.food = 0
        self.storage = {}
        self.prices = {}

        for plant_class in PLANTS:
            plant = plant_class()
            self.prices[plant.name] = plant.price
        for animal_class in ANIMALS:
            animal = animal_class()
            self.prices[animal.product] = animal.product_price

        chicken = Chicken()
        chicken.age = chicken.days
        self.animals.append(chicken)

    def add_to_storage(self, name, count):
        if name in self.storage:
            self.storage[name] = self.storage[name] + count
        else:
            self.storage[name] = count

    def buy_seeds(self, plant_class, count):
        plant = plant_class()
        cost = plant.seed_price * count
        if count <= 0 or cost > self.money:
            print("Не хватает денег")
            return False
        self.money = self.money - cost
        if plant.name in self.seeds:
            self.seeds[plant.name] = self.seeds[plant.name] + count
        else:
            self.seeds[plant.name] = count
        print("Куплены семена:", plant.name, count)
        return True

    def plant_seeds(self, plant_class, count):
        name = plant_class().name
        if self.seeds.get(name, 0) < count or count <= 0:
            print("Не хватает семян")
            return False
        if len(self.plants) + count > self.max_fields:
            print("Не хватает полей")
            return False
        for i in range(count):
            self.plants.append(plant_class())
        self.seeds[name] = self.seeds[name] - count
        print("Посажено:", name, count)
        return True

    def water(self):
        if len(self.plants) == 0:
            print("Поливать нечего")
            return False
        for plant in self.plants:
            plant.water()
        print("Растения политы")
        return True

    def harvest(self):
        count = 0
        left = []
        for plant in self.plants:
            if plant.is_ripe():
                self.add_to_storage(plant.name, plant.amount)
                count = count + 1
            else:
                left.append(plant)
        self.plants = left
        if count == 0:
            print("Созревшего урожая нет")
            return False
        print("Собрано полей:", count)
        return True

    def buy_animal(self, animal_class):
        animal = animal_class()
        if len(self.animals) >= self.max_animals:
            print("Нет места для животных")
            return False
        if animal.price > self.money:
            print("Не хватает денег")
            return False
        self.money = self.money - animal.price
        self.animals.append(animal)
        print("Куплено животное:", animal.name)
        return True

    def buy_food(self, count):
        cost = count * FOOD_PRICE
        if count <= 0 or cost > self.money:
            print("Не хватает денег")
            return False
        self.money = self.money - cost
        self.food = self.food + count
        print("Куплено корма:", count)
        return True

    def feed(self):
        count = 0
        for animal in self.animals:
            if not animal.fed and self.food >= animal.food:
                self.food = self.food - animal.food
                animal.feed()
                count = count + 1
        if count == 0:
            print("Некого кормить или не хватает корма")
            return False
        print("Накормлено животных:", count)
        return True

    def collect(self):
        count = 0
        for animal in self.animals:
            if animal.products > 0:
                self.add_to_storage(animal.product, animal.products)
                count = count + animal.products
                animal.products = 0
        if count == 0:
            print("Продуктов пока нет")
            return False
        print("Собрано продуктов:", count)
        return True

    def sell(self):
        total = 0
        for name in self.storage:
            total = total + self.storage[name] * self.prices[name]
        if total == 0:
            print("Продавать нечего")
            return False
        self.storage = {}
        self.money = self.money + total
        print("Всё продано за", total)
        return True

    def upgrade_price(self, base):
        return base + self.level * 50

    def upgrade(self, number):
        if number == 1:
            price = self.upgrade_price(100)
        elif number == 2:
            price = self.upgrade_price(200)
        else:
            price = self.upgrade_price(700)
        if price > self.money:
            print("Не хватает денег")
            return False
        self.money = self.money - price
        self.level = self.level + 1
        if number == 1:
            self.max_fields = self.max_fields + 1
        elif number == 2:
            self.max_animals = self.max_animals + 1
        else:
            self.max_actions = self.max_actions + 1
        print("Ферма улучшена, уровень:", self.level)
        return True

    def night(self):
        print()
        print("Наступила ночь, фермер спит")
        if random.randint(1, 10) == 1:
            print("Ночью прошёл дождь")
            for plant in self.plants:
                plant.water()

        plants = []
        for plant in self.plants:
            plant.next_day()
            if plant.is_dead():
                print("Засохло растение:", plant.name)
            else:
                plants.append(plant)
        self.plants = plants

        animals = []
        for animal in self.animals:
            animal.next_day()
            if animal.is_gone():
                print("Голодное животное убежало:", animal.name)
            else:
                animals.append(animal)
        self.animals = animals
        self.day = self.day + 1

    def is_win(self):
        return self.money >= GOAL and self.level >= GOAL_LEVEL

    def show(self):
        print("Поля:", len(self.plants), "из", self.max_fields)
        for plant in self.plants:
            print("  ", plant)
        print("Животные:", len(self.animals), "из", self.max_animals)
        for animal in self.animals:
            print("  ", animal)
        print("Семена:", self.seeds)
        print("Корм:", self.food)
        print("Склад:", self.storage)
