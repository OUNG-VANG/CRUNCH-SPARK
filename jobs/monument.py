import argparse

from pyspark.sql.functions import col, sum as spark_sum

from lib import create_spark_session, read_pageviews


def main():
    parser = argparse.ArgumentParser(
        description="Analyse des vues Wikimedia pour un monument donné"
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Chemin vers les fichiers Wikimedia"
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Dossier de sortie"
    )

    parser.add_argument(
        "--monument",
        required=True,
        help="Nom du monument, par exemple Tour_Eiffel"
    )

    args = parser.parse_args()

    spark = create_spark_session("WikimediaMonument")

    df = read_pageviews(spark, args.input)

    result = (
        df.filter(
            (col("project") == "fr")
            & (col("page") == args.monument)
        )
        .groupBy("page")
        .agg(
            spark_sum("views").alias("total_views")
        )
        .orderBy(col("total_views").desc())
    )

    result.show(truncate=False)

    (
        result.coalesce(1)
        .write
        .mode("overwrite")
        .option("header", True)
        .csv(args.output)
    )

    spark.stop()


if __name__ == "__main__":
    main()
