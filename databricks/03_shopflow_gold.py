# Databricks notebook source
# DBTITLE 1,Read Silver Orders
from pyspark.sql.functions import col,sum,count,round
df=spark.table("workspace.shopflow.silver_orders")
display(df)

# COMMAND ----------

# DBTITLE 1,Sales by country
# Sales by country
sales_by_country = (df.groupBy("country")
    .agg(round(sum("total_gbp"), 2).alias("total_sales_gbp"),
         count("order_id").alias("num_orders"))
    .orderBy(col("total_sales_gbp").desc()))
sales_by_country.write.mode("overwrite").saveAsTable("workspace.shopflow.gold_sales_by_country")
display(sales_by_country)

# COMMAND ----------

# DBTITLE 1,Sales by Product
# Sales by product
sales_by_product = (df.groupBy("product")
    .agg(round(sum("total_gbp"), 2).alias("total_sales_gbp"),
         sum("quantity").alias("units_sold"))
    .orderBy(col("total_sales_gbp").desc()))
sales_by_product.write.mode("overwrite").saveAsTable("workspace.shopflow.gold_sales_by_product")
display(sales_by_product)

# COMMAND ----------

# DBTITLE 1,Daily Sales
daily_sales = (df.groupBy("order_date").agg(round(sum("total_gbp"), 2).alias("total_sales_gbp"), count("order_id").alias("num_orders")).orderBy(col("order_date").desc()))
daily_sales.write.mode("overwrite").saveAsTable("workspace.shopflow.gold_daily_sales")
display(daily_sales)

# COMMAND ----------

# DBTITLE 1,Quality Check
from pyspark.sql.functions import col,upper
assert df.filter(col("unit_price").isNull()).count()==0, "Blank prices found!"
assert df.filter(col("quantity").isNull()).count()==0,"Blank quantity found!"
assert df.filter(col("customer_id").isNull()).count()==0,"Blank customer_id found!"
assert df.filter(col("country") != upper(col("country"))).count() == 0, "Messy country found!"
assert df.count()==df.dropDuplicates(["order_id"]).count(),"Duplicates found!"
print("All quality checks passed")