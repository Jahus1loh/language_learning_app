"""uv run python -m src.lingua.export -> CSV files in data/export/<DEVICE_ID>/."""
from src.lingua.config.config import Config
from src.lingua.config.settings import section
from src.lingua.events import EVENTS_FILE
from src.lingua.export.events_csv import export_events


def export_folder():
    return Config.DATA_DIR / section("export")["folder"] / Config.DEVICE_ID


def main():
    csv_path = export_folder() / "events.csv"
    count = export_events(Config.DATA_DIR / EVENTS_FILE, csv_path)
    print(f"{count} events -> {csv_path}")


if __name__ == "__main__":
    main()
