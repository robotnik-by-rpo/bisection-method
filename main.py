from src.logic.cli import CLI
import sys

def main(argv: list[str] | None = None) -> int:
    return CLI().run(argv)

if __name__ == "__main__":
    sys.exit(main())