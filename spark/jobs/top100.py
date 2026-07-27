import argparse

from pyspark.sql.functions import col, desc, sum as spark_sum

from lib import create_spark_session, read_pageviews


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    spark = create_spark_session("WikimediaTop100")

    df = read_pageviews(spark, args.input)

    result = (
        df.filter(col("project") == "fr")
        .groupBy("page")
        .agg(spark_sum("views").alias("total_views"))
        .orderBy(desc("total_views"))
        .limit(100)
    )

    result.show(20, truncate=False)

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
