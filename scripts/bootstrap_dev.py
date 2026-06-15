from __future__ import annotations

from app.infra.config.loader import load_settings


def main() -> None:
    settings = load_settings()
    print(f"Loaded {settings.app.name} in {settings.app.env} mode")


if __name__ == "__main__":
    main()

