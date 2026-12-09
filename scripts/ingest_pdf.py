import argparse

from src.ingestion.pipeline import ingest_pdf


def main():

    parser = argparse.ArgumentParser(
        description="Ingest a PDF into PostgreSQL"
    )

    parser.add_argument("file_path")

    args = parser.parse_args()

    result = ingest_pdf(args.file_path)

    for key, value in result.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()