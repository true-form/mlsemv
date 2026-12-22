"""Запуск игры «Симулятор фермера».

    python main.py            — новая игра (или продолжение, если есть сохранение)
    python main.py --new      — всегда новая игра
    python main.py --seed 42  — фиксированная случайность (для отладки)
"""
import argparse
import sys
from pathlib import Path

from farm import Farm
from game import Game

SAVE_FILE = Path(__file__).with_name("savegame.json")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):          # кириллица в консоли Windows
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Консольная игра «Симулятор фермера»")
    parser.add_argument("--new", action="store_true", help="начать новую игру, не загружая сохранение")
    parser.add_argument("--seed", type=int, default=None, help="зерно генератора случайных чисел")
    args = parser.parse_args()

    if SAVE_FILE.exists() and not args.new:
        answer = input("Найдено сохранение. Продолжить его? (д/н): ").strip().lower()
        if answer in ("д", "да", "y", "yes", ""):
            Game.load(SAVE_FILE).run()
            return
    Game(Farm(args.seed), SAVE_FILE).run()


if __name__ == "__main__":
    main()
