"""Run all five tasks with python -m solution from the repository root."""

from . import task1, task2, task3, task4, task5


def main():
    task1.main()
    task2.main()
    task3.main()
    task4.main([])
    task5.main()


if __name__ == "__main__":
    main()
