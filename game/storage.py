import json
from pathlib import Path


class ProgressStorage:
    """Lee y guarda el record local con manejo basico de errores."""

    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def load_high_score(self):
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
                return int(data.get("high_score", 0))
        except (FileNotFoundError, json.JSONDecodeError, OSError, ValueError):
            return 0

    def save_high_score(self, high_score):
        try:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            with self.file_path.open("w", encoding="utf-8") as file:
                json.dump({"high_score": high_score}, file, indent=2)
        except OSError:
            print("No se pudo guardar el progreso.")
