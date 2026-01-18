import pandas as pd
import numpy as np
import os

# ============================================================================
# STEP 1: LOAD ALL DATA FILES
# ============================================================================

print("=" * 80)
print("COFFEE HAVEN DATA INTEGRATION & ANALYTICS")
print("=" * 80)
print("\n[STEP 1] Loading data files...\n")

# Load all datasets
pos_header = pd.read_csv('data/pos_transactions_header_1000_v2.csv')
pos_products = pd.read_csv('data/pos_products_1000.csv')
pos_line = pd.read_csv('data/pos_transactions_line_2000.csv')
loyalty_members = pd.read_csv('data/loyalty_members_2000.csv')
loyalty_points = pd.read_csv('data/loyalty_points_activity_2000.csv')
online_orders = pd.read_csv('data/online_orders_2000.csv')
online_customers = pd.read_csv('data/online_customers_2000.csv')

print(f"✓ POS Headers: {len(pos_header)} records")
print(f"✓ POS Products: {len(pos_products)} records")
print(f"✓ POS Line Items: {len(pos_line)} records")
print(f"✓ Loyalty Members: {len(loyalty_members)} records")
print(f"✓ Loyalty Points: {len(loyalty_points)} records")
print(f"✓ Online Orders: {len(online_orders)} records")
print(f"✓ Online Customers: {len(online_customers)} records")

# ============================================================================
# STEP 2: DATA CLEANING & TRANSFORMATION
# ============================================================================

print("\n[STEP 2] Cleaning and transforming data...\n")

# --- POS Data Cleaning ---
# Convert datetime
pos_header['trans_datetime'] = pd.to_datetime(pos_header['trans_datetime'], format='%d/%m/%Y %H:%M', errors='coerce')
pos_header['date'] = pos_header['trans_datetime'].dt.date
pos_header['hour'] = pos_header['trans_datetime'].dt.hour
pos_header['day_of_week'] = pos_header['trans_datetime'].dt.day_name()
pos_header['month'] = pos_header['trans_datetime'].dt.to_period('M')

# Clean loyalty_member_id (handle empty strings and NaN)
pos_header['loyalty_member_id'] = pos_header['loyalty_member_id'].replace('', np.nan)
pos_header['loyalty_member_id'] = pd.to_numeric(pos_header['loyalty_member_id'], errors='coerce')
pos_header['is_loyalty'] = pos_header['loyalty_member_id'].notna()

# --- POS Line Items Cleaning ---
pos_line['line_discount'] = pd.to_numeric(pos_line['line_discount'], errors='coerce').fillna(0)
pos_line['unit_price'] = pd.to_numeric(pos_line['unit_price'], errors='coerce').fillna(0)
pos_line['quantity'] = pd.to_numeric(pos_line['quantity'], errors='coerce').fillna(1)
pos_line['line_total'] = pos_line['unit_price'] * pos_line['quantity'] - pos_line['line_discount']

# --- Products Cleaning ---
pos_products['unit_cost'] = pd.to_numeric(pos_products['unit_cost'], errors='coerce').fillna(0)
pos_products['list_price'] = pd.to_numeric(pos_products['list_price'], errors='coerce').fillna(0)

# --- Online Orders Cleaning ---
online_orders['order_datetime'] = pd.to_datetime(online_orders['order_datetime'], format='%d/%m/%Y %H:%M', errors='coerce')
online_orders['date'] = online_orders['order_datetime'].dt.date
online_orders['hour'] = online_orders['order_datetime'].dt.hour
online_orders['day_of_week'] = online_orders['order_datetime'].dt.day_name()
online_orders['month'] = online_orders['order_datetime'].dt.to_period('M')

online_orders['delivery_fee'] = pd.to_numeric(online_orders['delivery_fee'], errors='coerce').fillna(0)
online_orders['discount_amount'] = pd.to_numeric(online_orders['discount_amount'], errors='coerce').fillna(0)

# --- Loyalty Members Cleaning ---
loyalty_members['enrolment_date'] = pd.to_datetime(loyalty_members['enrolment_date'], format='%d/%m/%Y', errors='coerce')

print("✓ Date/time fields converted")
print("✓ Numeric fields cleaned")
print("✓ Loyalty flags created")

# ============================================================================
# STEP 3: DATA INTEGRATION
# ============================================================================

print("\n[STEP 3] Integrating datasets...\n")

# --- Integrate POS Data ---
# Merge POS header with line items
pos_integrated = pos_line.merge(pos_header, on='pos_receipt_id', how='left')

# Merge with products
pos_integrated = pos_integrated.merge(
    pos_products[['product_id', 'product_name', 'category', 'subcategory', 'size', 'unit_cost', 'list_price']], 
    on='product_id', 
    how='left'
)

# Calculate profit
pos_integrated['cost'] = pos_integrated['unit_cost'] * pos_integrated['quantity']
pos_integrated['profit'] = pos_integrated['line_total'] - pos_integrated['cost']
pos_integrated['channel'] = 'In-Store'

# --- Integrate Online Orders ---
# Merge online orders with products
online_integrated = online_orders.merge(
    pos_products[['product_id', 'product_name', 'category', 'subcategory', 'size', 'unit_cost', 'list_price']], 
    on='product_id', 
    how='left'
)

# Merge with online customers to get loyalty_member_id
online_integrated = online_integrated.merge(
    online_customers[['online_customer_id', 'loyalty_member_id']], 
    on='online_customer_id', 
    how='left'
)

# For online orders, we need to calculate line totals
# Assuming quantity is 1 for each order record (adjust if your data is different)
online_integrated['quantity'] = 1
online_integrated['line_total'] = online_integrated['list_price'] - online_integrated['discount_amount']
online_integrated['cost'] = online_integrated['unit_cost'] * online_integrated['quantity']
online_integrated['profit'] = online_integrated['line_total'] - online_integrated['cost'] - online_integrated['delivery_fee']
online_integrated['is_loyalty'] = online_integrated['loyalty_member_id'].notna()
online_integrated['channel'] = online_integrated['sales_channel']

# --- Create Unified Transaction Dataset ---
# Select common columns
pos_cols = ['pos_receipt_id', 'trans_datetime', 'date', 'hour', 'day_of_week', 'month', 
            'store_id', 'product_id', 'product_name', 'category', 'subcategory', 'size',
            'quantity', 'line_total', 'cost', 'profit', 'channel', 'is_loyalty', 'loyalty_member_id']

online_cols = ['online_order_id', 'order_datetime', 'date', 'hour', 'day_of_week', 'month',
               'store_id', 'product_id', 'product_name', 'category', 'subcategory', 'size',
               'quantity', 'line_total', 'cost', 'profit', 'channel', 'is_loyalty', 'loyalty_member_id']

# Rename to match
pos_unified = pos_integrated[pos_cols].copy()
pos_unified.rename(columns={'pos_receipt_id': 'transaction_id', 'trans_datetime': 'datetime'}, inplace=True)

online_unified = online_integrated[online_cols].copy()
online_unified.rename(columns={'online_order_id': 'transaction_id', 'order_datetime': 'datetime'}, inplace=True)

# Combine both datasets
unified_transactions = pd.concat([pos_unified, online_unified], ignore_index=True)

print(f"✓ Created unified transaction dataset: {len(unified_transactions)} records")
print(f"  - In-Store transactions: {len(pos_unified)}")
print(f"  - Online transactions: {len(online_unified)}")

# ============================================================================
# TASK 1: DATA ANALYTICS
# ============================================================================

print("\n" + "=" * 80)
print("TASK 1: DATA ANALYTICS")
print("=" * 80)

# ============================================================================
# QUESTION 1: In-Store vs Online Sales Comparison
# ============================================================================

print("\n" + "-" * 80)
print("Q1: How do in-store vs online sales compare by time, product, and location?")
print("-" * 80)

# --- By Channel Overall ---
print("\n1.1 Overall Sales by Channel:")
channel_summary = unified_transactions.groupby('channel').agg({
    'line_total': ['sum', 'mean', 'count'],
    'profit': ['sum', 'mean'],
    'transaction_id': 'nunique'
}).round(2)
channel_summary.columns = ['Total_Sales', 'Avg_Transaction', 'Line_Items', 'Total_Profit', 'Avg_Profit', 'Unique_Transactions']
print(channel_summary)

# --- By Time (Hour of Day) ---
print("\n1.2 Sales by Channel and Hour of Day:")
time_analysis = unified_transactions.groupby(['channel', 'hour']).agg({
    'line_total': 'sum',
    'transaction_id': 'nunique'
}).round(2)
time_analysis.columns = ['Total_Sales', 'Transactions']
time_pivot = time_analysis.reset_index().pivot(index='hour', columns='channel', values='Total_Sales')
print(time_pivot)

# --- By Day of Week ---
print("\n1.3 Sales by Channel and Day of Week:")
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
day_analysis = unified_transactions.groupby(['channel', 'day_of_week']).agg({
    'line_total': 'sum'
}).round(2)
day_pivot = day_analysis.reset_index().pivot(index='day_of_week', columns='channel', values='line_total')
day_pivot = day_pivot.reindex(day_order)
print(day_pivot)

# --- By Product Category ---
print("\n1.4 Sales by Channel and Product Category:")
product_analysis = unified_transactions.groupby(['channel', 'category']).agg({
    'line_total': 'sum',
    'quantity': 'sum'
}).round(2)
product_analysis.columns = ['Total_Sales', 'Total_Quantity']
product_pivot = product_analysis.reset_index().pivot(index='category', columns='channel', values='Total_Sales')
print(product_pivot)

# --- By Location (Store) ---
print("\n1.5 Sales by Channel and Store Location:")
location_analysis = unified_transactions.groupby(['channel', 'store_id']).agg({
    'line_total': 'sum',
    'profit': 'sum',
    'transaction_id': 'nunique'
}).round(2)
location_analysis.columns = ['Total_Sales', 'Total_Profit', 'Transactions']
print(location_analysis)

# ============================================================================
# QUESTION 2: Loyalty Programme Impact
# ============================================================================

print("\n" + "-" * 80)
print("Q2: How does the loyalty programme affect customer spend, visit frequency, and channel preference?")
print("-" * 80)

# --- Overall Loyalty Impact ---
print("\n2.1 Loyalty vs Non-Loyalty Overall Metrics:")
loyalty_summary = unified_transactions.groupby('is_loyalty').agg({
    'line_total': ['sum', 'mean', 'count'],
    'profit': ['sum', 'mean'],
    'transaction_id': 'nunique'
}).round(2)
loyalty_summary.columns = ['Total_Sales', 'Avg_Transaction', 'Line_Items', 'Total_Profit', 'Avg_Profit', 'Unique_Transactions']
# Safely rename index
loyalty_summary = loyalty_summary.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
print(loyalty_summary)

# --- Customer Spend Analysis ---
print("\n2.2 Average Spend per Customer:")
customer_spend = unified_transactions.groupby(['is_loyalty', 'loyalty_member_id']).agg({
    'line_total': 'sum'
}).reset_index()
avg_spend = customer_spend.groupby('is_loyalty')['line_total'].mean().round(2)
# Safely rename index
avg_spend = avg_spend.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
print(avg_spend)

# --- Visit Frequency ---
print("\n2.3 Visit Frequency (Transactions per Customer):")
visit_freq = unified_transactions.groupby(['is_loyalty', 'loyalty_member_id']).agg({
    'transaction_id': 'nunique'
}).reset_index()
avg_visits = visit_freq.groupby('is_loyalty')['transaction_id'].mean().round(2)
# Safely rename index
avg_visits = avg_visits.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
print(avg_visits)

# --- Channel Preference ---
print("\n2.4 Channel Preference by Loyalty Status:")
channel_pref = unified_transactions.groupby(['is_loyalty', 'channel']).agg({
    'transaction_id': 'nunique'
}).reset_index()
channel_pref_pivot = channel_pref.pivot(index='is_loyalty', columns='channel', values='transaction_id')
# Safely rename index
channel_pref_pivot = channel_pref_pivot.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
print(channel_pref_pivot)

# Calculate percentages
channel_pref_pct = channel_pref_pivot.div(channel_pref_pivot.sum(axis=1), axis=0) * 100
print("\nChannel Preference (%):")
print(channel_pref_pct.round(2))

# ============================================================================
# QUESTION 3: Product and Store Profitability
# ============================================================================

print("\n" + "-" * 80)
print("Q3: Which products and stores are most profitable, and which need attention?")
print("-" * 80)

# --- Product Profitability ---
print("\n3.1 Top 10 Most Profitable Products:")
product_profit = unified_transactions.groupby(['product_name', 'category']).agg({
    'profit': 'sum',
    'line_total': 'sum',
    'quantity': 'sum'
}).round(2)
product_profit['profit_margin'] = (product_profit['profit'] / product_profit['line_total'] * 100).round(2)
product_profit = product_profit.sort_values('profit', ascending=False)
print(product_profit.head(10))

print("\n3.2 Bottom 10 Products Needing Attention (Lowest Profit):")
print(product_profit.tail(10))

# --- Category Profitability ---
print("\n3.3 Profitability by Category:")
category_profit = unified_transactions.groupby('category').agg({
    'profit': 'sum',
    'line_total': 'sum',
    'quantity': 'sum'
}).round(2)
category_profit['profit_margin'] = (category_profit['profit'] / category_profit['line_total'] * 100).round(2)
category_profit = category_profit.sort_values('profit', ascending=False)
print(category_profit)

# --- Store Profitability ---
print("\n3.4 Store Performance Analysis:")
store_profit = unified_transactions.groupby('store_id').agg({
    'profit': 'sum',
    'line_total': 'sum',
    'transaction_id': 'nunique',
    'quantity': 'sum'
}).round(2)
store_profit['profit_margin'] = (store_profit['profit'] / store_profit['line_total'] * 100).round(2)
store_profit['avg_transaction'] = (store_profit['line_total'] / store_profit['transaction_id']).round(2)
store_profit = store_profit.sort_values('profit', ascending=False)
store_profit.columns = ['Total_Profit', 'Total_Sales', 'Transactions', 'Items_Sold', 'Profit_Margin_%', 'Avg_Transaction']
print(store_profit)

# --- Store-Channel Performance ---
print("\n3.5 Store Performance by Channel:")
store_channel = unified_transactions.groupby(['store_id', 'channel']).agg({
    'profit': 'sum',
    'line_total': 'sum'
}).round(2)
print(store_channel)

# ============================================================================
# SAVE RESULTS
# ============================================================================

print("\n" + "=" * 80)
print("SAVING PROCESSED DATA")
print("=" * 80)

output_dir = "output"
os.makedirs(output_dir, exist_ok=True)

# Save unified dataset
unified_transactions.to_csv('output/unified_transactions.csv', index=False)
print("\n✓ Saved: unified_transactions.csv")

# Save summary reports
with pd.ExcelWriter('output/analytics_report.xlsx', engine='openpyxl') as writer:
    channel_summary.to_excel(writer, sheet_name='Channel_Summary')
    time_pivot.to_excel(writer, sheet_name='Time_Analysis')
    product_pivot.to_excel(writer, sheet_name='Product_Analysis')
    loyalty_summary.to_excel(writer, sheet_name='Loyalty_Summary')
    product_profit.to_excel(writer, sheet_name='Product_Profitability')
    category_profit.to_excel(writer, sheet_name='Category_Profitability')
    store_profit.to_excel(writer, sheet_name='Store_Performance')

print("✓ Saved: analytics_report.xlsx (with multiple sheets)")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE!")
print("=" * 80)