from pyspark.sql import SparkSession
from pyspark.sql.functions import col, input_file_name, regexp_extract


def create_spark_session(app_name: str) -> SparkSession:
    return (
        SparkSession.builder
        .appName(app_name)
        .getOrCreate()
    )


def read_pageviews(spark: SparkSession, input_path: str):
    schema = "project string, page string, views long, bytes long"

    df = (
        spark.read
        .option("sep", " ")
        .schema(schema)
        .csv(input_path)
        .withColumn("source_file", input_file_name())
    )

    return df.filter(
        col("project").isNotNull()
        & col("page").isNotNull()
        & col("views").isNotNull()
    )