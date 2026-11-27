# Databricks notebook source
# DBTITLE 1,The Basic PySpark Pattern
#Regular PySpark pattern
#1. read() – Read source data.
#2. select() – Choose required columns.
#3. filter() / where() – Filter records.
#4. withColumn() – Create or transform columns.
#5. dropDuplicates() – Remove duplicates.
#6. groupBy() + agg() – Group and calculate metrics when needed.
#7. orderBy() – Sort records when needed.
#8. write() – Save the transformed data.

# COMMAND ----------

df=spark.read.csv("/Volumes/workspace/shopflow/shopflow_raw",header="True")
display(df)

# COMMAND ----------

# DBTITLE 1,Save as bronze table
df.write.mode("overwrite").saveAsTable("workspace.shopflow.bronze_orders")

# COMMAND ----------

# DBTITLE 1,Read raw exchange rates JSON
# Read raw exchange rates JSON from volume
rates_df = spark.read.json("/Volumes/workspace/shopflow/shopflow_raw/rates_2026-11-06.json")
display(rates_df)

# COMMAND ----------

# DBTITLE 1,Save rates as bronze table
# Save rates as bronze table
rates_df.write.mode("overwrite").saveAsTable("workspace.shopflow.bronze_rates")