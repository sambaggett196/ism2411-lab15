# Self-Assessment Questions:
# 1. Mostly, Q4 could outline each region's best month and use a simpler chart.
# 2. The Southh region drove about $576,600 in revenue, which is 29.1% above the regional average of $445,605.66. Revenue peaked in December at $195,214.59, which is 30.3% above the monthly average of $149,816.28. The median order was $143.00 while the mean was $389.07, with the mean 172.1% above the median. This right skew means a few very large orders pull the mean up, so the median better describes a typical order.
# 3. The most difficult part of this lab was creating the pivot table for Q4. I had to look up the syntax for reindexing the columns to ensure that all months were included, even if a region had no revenue in a given month. I also had to look up how to use the fill_value parameter to fill in missing values with 0.

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])

print(df.head())
print(df.groupby("region")["revenue"].sum().reset_index())

df["month"] = df["order_date"].dt.month
os.makedirs("charts", exist_ok=True)

print(df["month"])

print("Duplicate order IDs:", df["order_id"].duplicated().sum())
print("Years in data:", sorted(df["order_date"].dt.year.dropna().unique().tolist()))
# "count" counts non-blank values

# Exercise 1:
# Business question: Which region brings in the most revenue?

by_region = df.groupby("region").agg({"revenue": "sum", "order_id": "count"}).reset_index()
by_region["aov"] = by_region["revenue"] / by_region["order_id"]

print(by_region.sort_values("aov", ascending=False))

by_region = (df.groupby("region")["revenue"].sum().reset_index()).sort_values("revenue", ascending=False)

plt.figure(figsize=(10, 5))
plt.bar(by_region["region"], by_region["revenue"], color="skyblue")
plt.title("Total Revenue by Region")
plt.xlabel("Region")
plt.ylabel("Revenue ($)")
plt.tight_layout()
plt.savefig("charts/q1_revenue_by_region.png", dpi=150)
plt.show()

top = by_region.iloc[0]

print(f"{top['region']} is the top region with ${top['revenue']:,.2f} in revenue.")

# Exercise 2:
# Business question: Which month has the highest revenue?

monthly = df.groupby("month")["revenue"].sum().reset_index()
month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

plt.figure(figsize=(10, 5))
plt.plot(monthly["month"], monthly["revenue"], marker="o", linewidth=2, color="skyblue")
plt.xticks(monthly["month"], month_names)
plt.title("Monthly Revenue Trend")
plt.xlabel("Month")
plt.ylabel("Revenue ($)")
plt.tight_layout()
plt.savefig("charts/q2_monthly_trend.png", dpi=150)
plt.show()

peak = monthly.loc[monthly["revenue"].idxmax()]
average = monthly["revenue"].mean()
pct_above = (peak["revenue"] - average) / average * 100
print(f"Revenue peaked in {month_names[int(peak['month'])-1]}," f"{pct_above:.1f}% above the monthly average.")

# Exercise 3:
# Business question: What does a typical order look like?

plt.figure(figsize=(10, 5))
plt.hist(df["revenue"], bins=20, color="skyblue", edgecolor="black")
plt.title("Distribution of Order Size")
plt.xlabel("OrderRevenue ($)")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig("charts/q3_order_distribution.png", dpi=150)
plt.show()

median = df["revenue"].median()
mean = df["revenue"].mean()
skew = df["revenue"].skew()
print(f"Median order size: ${median:,.2f}")
print(f"Mean order size: ${mean:,.2f}")

if skew > 0.5:
    print("The distribution is right-skewed, so large orders pull the mean upward "
          "and an analyst should use the median to describe a typical order.")
elif skew < -0.5:
    print("The distribution is left-skewed, so small orders pull the mean downward "
          "and an analyst should use the median to describe a typical order.")
else:
    print("The distribution is approximately symmetric, so the mean and median "
          "should be close and an analyst can reasonably use the mean.")

# Exercise 4:
# Business question: When does each region have its strongest and weakest months?

region_month = (df.pivot_table(index="region", columns="month", values="revenue", aggfunc="sum", fill_value =0).reindex(columns=range(1, 13), fill_value=0))
region_month.columns = month_names

plt.figure(figsize=(12, 5))
sns.heatmap(region_month, annot=True, fmt=".0f", cmap="Blues", annot_kws={"size": 7}, cbar_kws={"label": "Revenue ($)"})
plt.title("Revenue by Region and Month")
plt.xlabel("Month")
plt.ylabel("Region")
plt.tight_layout()
plt.savefig("charts/q4_region_month_heatmap.png", dpi=150)
plt.show()

# Chart Choice: a heatmap compares two categorical variables (region and month) and shows the revenue values in a color-coded format. This allows for easy identification of patterns, such as which months are strongest or weakest for each region. A manager could use this to time marketing campaigns or promotions to boost sales in weaker months or regions.

# Exercise 5: Seaborn version of Exercise 3
# Business question: What does a typical orer look like?

plt.figure(figsize=(10, 5))
sns.histplot(data=df, x= "revenue", bins=20, kde=True, color="steelblue")
plt.title("Distribution of Order Size (Seaborn)")
plt.xlabel("Order Revenue ($)")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig("charts/q5_order_distribution_seaborn.png", dpi=150)
plt.show()

# Difference Observation: adding kde=True draws a smooth density curve over the bars in one argument, which makes the shape of the distribution easier to see.

# Exercise 6:
# Business question: Which region has the most orders, and which region has the highest average order value?

region_stats = (df.groupby("region").agg({"revenue": "sum", "order_id": "count"}).reset_index().rename(columns={"revenue": "total_revenue", "order_id": "order_count"}))
region_stats["aov"] = region_stats["total_revenue"] / region_stats["order_count"]

print(region_stats.sort_values("aov", ascending=False))

most_orders = region_stats.loc[region_stats["order_count"].idxmax()]
highest_aov = region_stats.loc[region_stats["aov"].idxmax()]

print(f"Most orders: {most_orders['region']} ({most_orders['order_count']:,})")
print(f"Highest average order value: {highest_aov['region']} (${highest_aov['aov']:,.2f})")

# Most orders: South (1,459)
# Highest average order value: North ($423.74)