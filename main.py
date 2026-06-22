def main():
    try:
        from game.controller import GameController
    except ModuleNotFoundError as error:
        if error.name == "pygame":
            print("Pygame no esta instalado.")
            print("Ejecuta: py -3 -m pip install -r requirements.txt")
            return
        raise

    game = GameController()
    game.run()


if __name__ == "__main__":
    main()
