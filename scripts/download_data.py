from __future__ import annotations

import argparse
import time
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


BASE_URL = "https://dumps.wikimedia.org/other/pageviews"


def build_file_url(day: date, hour: int) -> tuple[str, str]:
    year = day.strftime("%Y")
    month = day.strftime("%Y-%m")
    timestamp = day.strftime("%Y%m%d")

    filename = f"pageviews-{timestamp}-{hour:02d}0000.gz"
    url = f"{BASE_URL}/{year}/{month}/{filename}"

    return url, filename


def download_file(
    url: str,
    destination: Path,
    retries: int = 3,
) -> None:
    if destination.exists() and destination.stat().st_size > 0:
        print(f"[OK] Déjà présent : {destination.name}")
        return

    request = Request(
        url,
        headers={"User-Agent": "IPSSI-Spark-Project/1.0"},
    )

    for attempt in range(1, retries + 1):
        try:
            print(f"[DOWNLOAD] {url}")

            with urlopen(request, timeout=120) as response:
                with destination.open("wb") as output_file:
                    while chunk := response.read(1024 * 1024):
                        output_file.write(chunk)

            print(
                f"[OK] {destination.name} "
                f"({destination.stat().st_size / 1024 / 1024:.2f} Mo)"
            )
            return

        except (HTTPError, URLError, TimeoutError) as error:
            print(f"[ERREUR] Tentative {attempt}/{retries} : {error}")

            if destination.exists():
                destination.unlink()

            if attempt < retries:
                time.sleep(5)
            else:
                raise RuntimeError(
                    f"Impossible de télécharger {url}"
                ) from error


def download_period(start_day: date, number_of_days: int) -> None:
    month_directory = Path("data/raw") / start_day.strftime("%Y-%m")
    month_directory.mkdir(parents=True, exist_ok=True)

    expected_files = number_of_days * 24
    downloaded = 0

    for day_offset in range(number_of_days):
        current_day = start_day + timedelta(days=day_offset)

        for hour in range(24):
            url, filename = build_file_url(current_day, hour)
            destination = month_directory / filename

            download_file(url, destination)
            downloaded += 1

            print(f"Progression : {downloaded}/{expected_files}")

    actual_files = list(month_directory.glob("*.gz"))

    print()
    print("Téléchargement terminé")
    print(f"Dossier : {month_directory}")
    print(f"Fichiers attendus : {expected_files}")
    print(f"Fichiers présents : {len(actual_files)}")

    if len(actual_files) != expected_files:
        raise RuntimeError(
            "Le nombre de fichiers téléchargés est incorrect."
        )


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Téléchargement des pageviews Wikimedia."
    )

    parser.add_argument(
        "--start",
        required=True,
        help="Date de début au format AAAA-MM-JJ.",
    )

    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Nombre de jours à télécharger.",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_arguments()

    try:
        start_day = datetime.strptime(
            args.start,
            "%Y-%m-%d",
        ).date()
    except ValueError as error:
        raise SystemExit(
            "La date doit respecter le format AAAA-MM-JJ."
        ) from error

    if args.days <= 0:
        raise SystemExit("--days doit être supérieur à zéro.")

    download_period(start_day, args.days)


if __name__ == "__main__":
    main()