import time
import random
import string
from datetime import datetime
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, count, avg, regexp_extract
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, DoubleType
import os


class PySparkETLJob:
    def __init__(self, job_id: str, update_callback):
        self.job_id = job_id
        self.update_callback = update_callback
        self.output_dir = f"/tmp/etl_output/{job_id}"
        os.makedirs(self.output_dir, exist_ok=True)

    def log(self, message: str):
        """Send log message to job manager"""
        self.update_callback(message=message)

    def update_progress(self, progress: int, step: str):
        """Update job progress"""
        self.update_callback(progress=progress, step=step)

    def generate_sample_data(self, spark):
        """Step 1: Generate 10,000 sample CSV records"""
        self.log("Starting data generation...")
        self.update_progress(0, "Generating sample data")

        # Generate sample data
        cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix",
                  "Philadelphia", "San Antonio", "San Diego", "Dallas", "San Jose"]
        domains = ["gmail.com", "yahoo.com", "hotmail.com", "company.com", "example.com"]

        data = []
        for i in range(10000):
            name = ''.join(random.choices(string.ascii_uppercase, k=1)) + \
                   ''.join(random.choices(string.ascii_lowercase, k=random.randint(4, 8)))
            email = f"{name.lower()}{random.randint(1, 999)}@{random.choice(domains)}"

            # Add some invalid emails intentionally
            if random.random() < 0.05:
                email = f"invalid_{i}"

            age = random.randint(10, 110)  # Some outside 18-100 range
            city = random.choice(cities)
            amount = round(random.uniform(10.0, 5000.0), 2)

            data.append((name, email, age, city, amount))

            # Simulate progress
            if i % 1000 == 0:
                progress = int((i / 10000) * 20)  # 0-20% for this step
                self.update_progress(progress, "Generating sample data")
                time.sleep(0.5)

        # Add some duplicates intentionally
        data.extend(data[:100])

        schema = StructType([
            StructField("name", StringType(), True),
            StructField("email", StringType(), True),
            StructField("age", IntegerType(), True),
            StructField("city", StringType(), True),
            StructField("amount", DoubleType(), True)
        ])

        df = spark.createDataFrame(data, schema)
        self.log(f"Generated {df.count()} records (including duplicates)")
        self.update_progress(20, "Data generation complete")

        return df

    def clean_data(self, spark, df):
        """Step 2: Clean data - remove duplicates, validate emails, filter ages"""
        self.log("Starting data cleaning...")
        self.update_progress(25, "Cleaning data")

        initial_count = df.count()
        self.log(f"Initial record count: {initial_count}")

        time.sleep(3)
        self.update_progress(30, "Removing duplicates")

        # Remove duplicates
        df_dedup = df.dropDuplicates()
        dedup_count = df_dedup.count()
        self.log(f"After deduplication: {dedup_count} records ({initial_count - dedup_count} duplicates removed)")

        time.sleep(3)
        self.update_progress(35, "Validating email addresses")

        # Validate emails (simple regex check)
        df_valid_email = df_dedup.filter(col("email").rlike(r"^[\w\.-]+@[\w\.-]+\.\w+$"))
        valid_email_count = df_valid_email.count()
        self.log(f"After email validation: {valid_email_count} records ({dedup_count - valid_email_count} invalid emails removed)")

        time.sleep(3)
        self.update_progress(40, "Filtering age range (18-100)")

        # Filter ages 18-100
        df_clean = df_valid_email.filter((col("age") >= 18) & (col("age") <= 100))
        final_count = df_clean.count()
        self.log(f"After age filtering: {final_count} records ({valid_email_count - final_count} out-of-range ages removed)")

        self.update_progress(50, "Data cleaning complete")

        return df_clean

    def transform_data(self, spark, df):
        """Step 3: Transform - aggregate by city, calculate age group averages"""
        self.log("Starting data transformation...")
        self.update_progress(55, "Aggregating data by city")

        time.sleep(3)

        # Aggregate by city
        city_agg = df.groupBy("city").agg(
            count("*").alias("total_records"),
            avg("age").alias("avg_age"),
            avg("amount").alias("avg_amount")
        ).orderBy(col("total_records").desc())

        self.log(f"Aggregated data for {city_agg.count()} cities")

        time.sleep(3)
        self.update_progress(65, "Calculating age group statistics")

        # Add age groups
        from pyspark.sql.functions import when

        df_with_age_group = df.withColumn(
            "age_group",
            when(col("age") < 30, "18-29")
            .when(col("age") < 40, "30-39")
            .when(col("age") < 50, "40-49")
            .when(col("age") < 60, "50-59")
            .otherwise("60+")
        )

        time.sleep(3)
        self.update_progress(70, "Aggregating by age groups")

        age_group_agg = df_with_age_group.groupBy("age_group").agg(
            count("*").alias("total_records"),
            avg("amount").alias("avg_amount")
        ).orderBy("age_group")

        self.log(f"Calculated statistics for {age_group_agg.count()} age groups")

        self.update_progress(80, "Transformation complete")

        return df_with_age_group, city_agg, age_group_agg

    def export_data(self, df_transformed, city_agg, age_group_agg):
        """Step 4: Export to Parquet"""
        self.log("Starting data export...")
        self.update_progress(85, "Exporting transformed data to Parquet")

        time.sleep(2)

        # Export main dataset
        main_output = f"{self.output_dir}/transformed_data"
        df_transformed.write.mode("overwrite").parquet(main_output)
        self.log(f"Exported transformed data to {main_output}")

        time.sleep(2)
        self.update_progress(90, "Exporting city aggregations")

        # Export city aggregations
        city_output = f"{self.output_dir}/city_aggregations"
        city_agg.write.mode("overwrite").parquet(city_output)
        self.log(f"Exported city aggregations to {city_output}")

        time.sleep(2)
        self.update_progress(95, "Exporting age group aggregations")

        # Export age group aggregations
        age_output = f"{self.output_dir}/age_group_aggregations"
        age_group_agg.write.mode("overwrite").parquet(age_output)
        self.log(f"Exported age group aggregations to {age_output}")

        self.update_progress(100, "Export complete")

        return {
            "main_output": main_output,
            "city_output": city_output,
            "age_output": age_output
        }

    def run(self):
        """Execute the full ETL pipeline"""
        try:
            self.log("Initializing Spark session...")

            spark = SparkSession.builder \
                .appName(f"ETL-Job-{self.job_id}") \
                .master("local[*]") \
                .config("spark.driver.memory", "2g") \
                .getOrCreate()

            spark.sparkContext.setLogLevel("WARN")

            self.log("Spark session initialized successfully")

            # Step 1: Generate data
            df_raw = self.generate_sample_data(spark)

            # Step 2: Clean data
            df_clean = self.clean_data(spark, df_raw)

            # Step 3: Transform data
            df_transformed, city_agg, age_group_agg = self.transform_data(spark, df_clean)

            # Step 4: Export data
            export_paths = self.export_data(df_transformed, city_agg, age_group_agg)

            # Collect results for display
            self.log("Collecting results summary...")

            city_results = city_agg.collect()
            age_results = age_group_agg.collect()

            results = {
                "total_records": df_transformed.count(),
                "output_paths": export_paths,
                "city_stats": [
                    {
                        "city": row["city"],
                        "total_records": row["total_records"],
                        "avg_age": round(row["avg_age"], 2),
                        "avg_amount": round(row["avg_amount"], 2)
                    }
                    for row in city_results
                ],
                "age_group_stats": [
                    {
                        "age_group": row["age_group"],
                        "total_records": row["total_records"],
                        "avg_amount": round(row["avg_amount"], 2)
                    }
                    for row in age_results
                ]
            }

            spark.stop()
            self.log("ETL job completed successfully!")

            return results

        except Exception as e:
            self.log(f"Error during ETL execution: {str(e)}")
            raise
