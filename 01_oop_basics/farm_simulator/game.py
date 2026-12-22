from farm import Farm, PLANTS, ANIMALS, FOOD_PRICE, GOAL, GOAL_LEVEL


def input_number(text):
    while True:
        value = input(text)
        if value.isdigit():
            return int(value)
        print("Введите число")


class Game:
    def __init__(self):
        self.farm = Farm()
        self.actions = 0

    def print_menu(self):
        print()
        print("День", self.farm.day, "| Действие", self.actions + 1, "из", self.farm.max_actions)
        print("Деньги:", self.farm.money, "| Уровень фермы:", self.farm.level)
        print("1 - купить семена")
        print("2 - посадить семена")
        print("3 - полить растения")
        print("4 - собрать урожай")
        print("5 - купить животное")
        print("6 - купить корм")
        print("7 - покормить животных")
        print("8 - собрать продукты")
        print("9 - продать всё со склада")
        print("10 - улучшить ферму")
        print("11 - посмотреть ферму")
        print("12 - лечь спать")
        print("0 - выйти")

    def choose_plant(self):
        for i in range(len(PLANTS)):
            plant = PLANTS[i]()
            print(i + 1, "-", plant.name, "| семена:", plant.seed_price, "| дней:", plant.days, "| урожай:", plant.amount, "шт. по", plant.price)
        number = input_number("Номер: ")
        if number < 1 or number > len(PLANTS):
            print("Нет такого номера")
            return None
        return PLANTS[number - 1]

    def choose_animal(self):
        for i in range(len(ANIMALS)):
            animal = ANIMALS[i]()
            print(i + 1, "-", animal.name, "| цена:", animal.price, "| корм в день:", animal.food, "|", animal.product, "по", animal.product_price)
        number = input_number("Номер: ")
        if number < 1 or number > len(ANIMALS):
            print("Нет такого номера")
            return None
        return ANIMALS[number - 1]

    def choose_upgrade(self):
        print("1 - ещё одно поле:", self.farm.upgrade_price(100))
        print("2 - ещё одно место для животного:", self.farm.upgrade_price(200))
        print("3 - ещё одно действие в день:", self.farm.upgrade_price(700))
        number = input_number("Номер: ")
        if number < 1 or number > 3:
            print("Нет такого номера")
            return None
        return number

    def do_action(self, choice):
        if choice == 1:
            plant = self.choose_plant()
            if plant is None:
                return False
            count = input_number("Сколько: ")
            return self.farm.buy_seeds(plant, count)
        elif choice == 2:
            print("Ваши семена:", self.farm.seeds)
            plant = self.choose_plant()
            if plant is None:
                return False
            count = input_number("Сколько: ")
            return self.farm.plant_seeds(plant, count)
        elif choice == 3:
            return self.farm.water()
        elif choice == 4:
            return self.farm.harvest()
        elif choice == 5:
            animal = self.choose_animal()
            if animal is None:
                return False
            return self.farm.buy_animal(animal)
        elif choice == 6:
            print("Цена корма:", FOOD_PRICE)
            count = input_number("Сколько: ")
            return self.farm.buy_food(count)
        elif choice == 7:
            return self.farm.feed()
        elif choice == 8:
            return self.farm.collect()
        elif choice == 9:
            return self.farm.sell()
        elif choice == 10:
            number = self.choose_upgrade()
            if number is None:
                return False
            return self.farm.upgrade(number)
        else:
            print("Нет такого действия")
            return False

    def start(self):
        print("Симулятор фермера")
        print("Цель: заработать", GOAL, "монет и улучшить ферму до уровня", GOAL_LEVEL)

        while True:
            self.print_menu()
            choice = input_number("Выберите действие: ")

            if choice == 0:
                print("Игра окончена")
                break
            elif choice == 11:
                self.farm.show()
            elif choice == 12:
                self.farm.night()
                self.actions = 0
            else:
                if self.do_action(choice):
                    self.actions = self.actions + 1

            if self.farm.is_win():
                print("Вы победили за", self.farm.day, "дней!")
                break

            if self.actions >= self.farm.max_actions:
                self.farm.night()
                self.actions = 0
