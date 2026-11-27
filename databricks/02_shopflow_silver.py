# Databricks notebook source
# DBTITLE 1,Read bronze orders
df = spark.table("workspace.shopflow.bronze_orders")
display(df)

# COMMAND ----------

# DBTITLE 1,show duplicates rows from all columns
from pyspark.sql.functions import count
bronze = spark.table("workspace.shopflow.bronze_orders")
dupes = bronze.groupBy(bronze.columns).count().filter("count>1")
display(dupes)





# COMMAND ----------

# DBTITLE 1,Remove duplicates
# Remove duplicate orders
print("Rows before:", df.count())
df = df.dropDuplicates()
print("Rows after:", df.count())

# COMMAND ----------

# DBTITLE 1,After Duplicates removed
df = df.dropDuplicates(["order_id"])
display(df)


# COMMAND ----------

# DBTITLE 1,Standardise country names
# Here in this table we can see the country col  with uppercase and no spaces perfect  data
from pyspark.sql.functions import col,trim,upper
df = df.withColumn("country",upper(trim(col("country"))))
display(df)
                        

# COMMAND ----------

# DBTITLE 1,Converting from text - int
#withColumn takes only 2 things
df = df.withColumn("quantity",trim(col("quantity")).cast("int"))
display(df)
df.printSchema()

# COMMAND ----------

# DBTITLE 1,Removing negative quantities
df = df.filter(col("quantity")>0)
display(df)

# COMMAND ----------

# DBTITLE 1,Convert price to number
#Convert price to number and count blanks
#df = df.withColumn("unit_price",col("unit_price").cast("double"))
df = df.withColumn("unit_price", col("unit_price").cast("double"))
display(df)

# COMMAND ----------

# DBTITLE 1,Build product price list
#Filling the null values
#Table Name price_list
from pyspark.sql.functions import max as max_
price_list = (df.filter(col("unit_price").isNotNull()).groupBy("product").agg(max_("unit_price").alias("list_price")))
display(price_list)



# COMMAND ----------

# DBTITLE 1,Fill blank prices
from pyspark.sql.functions import coalesce
df = df.join(price_list, on ="product", how="left")
df = df.withColumn("unit_price",coalesce(col("unit_price"),col("list_price")))
df=df.drop("list_price")
display(df)

# COMMAND ----------

from pyspark.sql.functions import coalesce
df = df.join(price_list, on="product", how="left")
df = df.withColumn("unit_price", coalesce(col("unit_price"), col("list_price")))
df = df.drop("list_price")
print("Blank prices:", df.filter(col("unit_price").isNull()).count())
display(df)

# COMMAND ----------

display(df.select("order_date").distinct())

# COMMAND ----------

#from pyspark.sql.functions import expr
#df = df.withColumn("order_date", expr("coalesce(try_to_date(order_date, 'yyyy-MM-dd'), try_to_date(order_date, 'dd/MM/yy'))"))
#print("Bad dates:", df.filter(col("order_date").isNull()).count())
#display(df)

from pyspark.sql.functions import expr, col
df = df.withColumn("order_date", expr("coalesce(try_to_date(order_date, 'yyyy-MM-dd'), try_to_date(order_date, 'dd/MM/yy'))"))
print("Bad dates:", df.filter(col("order_date").isNull()).count())
display(df)

# COMMAND ----------

# DBTITLE 1,Get exchange rates
#Get Exchange rates from Bronze
rates = spark.table("workspace.shopflow.bronze_rates").first()
eur_rates = rates["rates"]["EUR"]
usd_rates = rates["rates"]["USD"]
print("1 GBP = ", eur_rates)
print("1GBP = ", usd_rates)

# COMMAND ----------

# DBTITLE 1,Converting each price to GBP
# Convert every price to GBP
from pyspark.sql.functions import when,round
df=df.withColumn("unit_price_gbp",round(when(col("currency")=="EUR",col("unit_price")/eur_rates).when(col("currency")=="USD",col("unit_price")/usd_rates).otherwise(col("unit_price")),2))
display(df)

# COMMAND ----------

# DBTITLE 1,Add order total in GBP
# Add order total in GBP
#Basically all products values adding 
df = df.withColumn("total_gbp",round(col("unit_price_gbp")* col("quantity"),2))
display(df.select("order_id","quantity","unit_price","unit_price_gbp"))

# COMMAND ----------

# DBTITLE 1,Save all Silver Table
# Save cleaned orders as silver table
df.write.mode("overwrite").saveAsTable("workspace.shopflow.silver_orders")
print("Saved silver_orders with", df.count(), "rows")