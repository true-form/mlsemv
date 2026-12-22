from entities import Wheat, Chicken, Cow
from farm import Farm

farm = Farm()
assert farm.money == 100
assert farm.max_fields == 5
assert farm.max_animals == 3
assert farm.seeds["Пшеница"] == 2
assert len(farm.animals) == 1

wheat = Wheat()
for i in range(3):
    wheat.water()
    wheat.next_day()
assert wheat.is_ripe()

wheat = Wheat()
for i in range(3):
    wheat.next_day()
assert wheat.is_dead()

cow = Cow()
for i in range(6):
    cow.feed()
    cow.next_day()
assert cow.is_adult()
assert cow.products == 1

assert farm.plant_seeds(Wheat, 2)
for i in range(3):
    farm.water()
    farm.night()
assert farm.harvest()
assert farm.sell()
assert farm.money == 100 + 2 * 3 * 9

assert not farm.buy_animal(Cow)
assert farm.buy_animal(Chicken)

print("Все проверки пройдены")
