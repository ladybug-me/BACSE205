import asyncio
from .ui.app import main_menu


def main():
    asyncio.run(main_menu())


if __name__ == "__main__":
    main()
