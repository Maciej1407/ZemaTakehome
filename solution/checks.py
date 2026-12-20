"""Run python -m solution.checks or python solution/checks.py."""

if __package__:
    from .src.checks import main
else:
    from src.checks import main

if __name__ == "__main__":
    main()
