import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set style for better visualizations
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

print("=" * 80)
print("COFFEE HAVEN - TASK 2: INTEGRATED VISUALIZATIONS")
print("=" * 80)

# ============================================================================
# LOAD PROCESSED DATA
# ============================================================================

print("\n[STEP 1] Loading processed data...\n")

# Load the unified transactions dataset created in Task 1
unified_transactions = pd.read_csv('output/unified_transactions.csv')

# Convert date columns back to datetime
unified_transactions['datetime'] = pd.to_datetime(unified_transactions['datetime'])
unified_transactions['date'] = pd.to_datetime(unified_transactions['date'])

print(f"✓ Loaded {len(unified_transactions)} transactions")

# ============================================================================
# VISUALIZATION 1: SALES BY CHANNEL, STORE, PRODUCT, AND TIME
# ============================================================================

print("\n[STEP 2] Creating Visualization 1: Sales Analysis...\n")

# Create a large figure with multiple subplots
fig1 = plt.figure(figsize=(20, 12))
fig1.suptitle('Coffee Haven: Sales Performance Analysis by Channel, Store, Product & Time', 
              fontsize=20, fontweight='bold', y=0.995)

# ------------------------------------------------------------------------
# SUBPLOT 1: Sales by Channel (Overall)
# ------------------------------------------------------------------------
ax1 = plt.subplot(3, 3, 1)
channel_sales = unified_transactions.groupby('channel')['line_total'].sum().sort_values(ascending=False)
colors_channel = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
bars1 = ax1.bar(channel_sales.index, channel_sales.values, color=colors_channel[:len(channel_sales)])
ax1.set_title('Total Sales by Channel', fontsize=14, fontweight='bold', pad=10)
ax1.set_ylabel('Total Sales ($)', fontsize=11, fontweight='bold')
ax1.set_xlabel('Channel', fontsize=11, fontweight='bold')
ax1.tick_params(axis='x', rotation=45)
ax1.grid(axis='y', alpha=0.3)

# Add value labels on bars
for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             f'${height:,.0f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

# ------------------------------------------------------------------------
# SUBPLOT 2: Sales by Hour of Day
# ------------------------------------------------------------------------
ax2 = plt.subplot(3, 3, 2)
hourly_sales = unified_transactions.groupby(['hour', 'channel'])['line_total'].sum().reset_index()
for channel in hourly_sales['channel'].unique():
    channel_data = hourly_sales[hourly_sales['channel'] == channel]
    ax2.plot(channel_data['hour'], channel_data['line_total'], 
             marker='o', linewidth=2.5, markersize=6, label=channel)
ax2.set_title('Sales by Hour of Day', fontsize=14, fontweight='bold', pad=10)
ax2.set_ylabel('Total Sales ($)', fontsize=11, fontweight='bold')
ax2.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
ax2.legend(loc='best', frameon=True, shadow=True)
ax2.grid(alpha=0.3)
ax2.set_xticks(range(0, 24, 2))

# ------------------------------------------------------------------------
# SUBPLOT 3: Sales by Day of Week
# ------------------------------------------------------------------------
ax3 = plt.subplot(3, 3, 3)
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
daily_sales = unified_transactions.groupby(['day_of_week', 'channel'])['line_total'].sum().reset_index()
daily_sales['day_of_week'] = pd.Categorical(daily_sales['day_of_week'], categories=day_order, ordered=True)
daily_sales = daily_sales.sort_values('day_of_week')

pivot_daily = daily_sales.pivot(index='day_of_week', columns='channel', values='line_total').fillna(0)
pivot_daily.plot(kind='bar', ax=ax3, width=0.8, color=colors_channel[:len(pivot_daily.columns)])
ax3.set_title('Sales by Day of Week', fontsize=14, fontweight='bold', pad=10)
ax3.set_ylabel('Total Sales ($)', fontsize=11, fontweight='bold')
ax3.set_xlabel('Day of Week', fontsize=11, fontweight='bold')
ax3.legend(title='Channel', loc='best', frameon=True, shadow=True)
ax3.tick_params(axis='x', rotation=45)
ax3.grid(axis='y', alpha=0.3)

# ------------------------------------------------------------------------
# SUBPLOT 4: Sales by Product Category
# ------------------------------------------------------------------------
ax4 = plt.subplot(3, 3, 4)
category_sales = unified_transactions.groupby('category')['line_total'].sum().sort_values(ascending=False)
wedges, texts, autotexts = ax4.pie(category_sales.values, labels=category_sales.index, 
                                     autopct='%1.1f%%', startangle=90,
                                     colors=sns.color_palette('Set2', len(category_sales)))
ax4.set_title('Sales Distribution by Product Category', fontsize=14, fontweight='bold', pad=10)
for autotext in autotexts:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
    autotext.set_fontsize(10)

# ------------------------------------------------------------------------
# SUBPLOT 5: Top 10 Products by Sales
# ------------------------------------------------------------------------
ax5 = plt.subplot(3, 3, 5)
product_sales = unified_transactions.groupby('product_name')['line_total'].sum().sort_values(ascending=False).head(10)
bars5 = ax5.barh(range(len(product_sales)), product_sales.values, color=sns.color_palette('viridis', 10))
ax5.set_yticks(range(len(product_sales)))
ax5.set_yticklabels(product_sales.index, fontsize=10)
ax5.set_title('Top 10 Products by Sales', fontsize=14, fontweight='bold', pad=10)
ax5.set_xlabel('Total Sales ($)', fontsize=11, fontweight='bold')
ax5.grid(axis='x', alpha=0.3)
ax5.invert_yaxis()

# Add value labels
for i, (bar, value) in enumerate(zip(bars5, product_sales.values)):
    ax5.text(value, i, f' ${value:,.0f}', va='center', fontsize=9, fontweight='bold')

# ------------------------------------------------------------------------
# SUBPLOT 6: Sales by Store
# ------------------------------------------------------------------------
ax6 = plt.subplot(3, 3, 6)
store_sales = unified_transactions.groupby(['store_id', 'channel'])['line_total'].sum().reset_index()
pivot_store = store_sales.pivot(index='store_id', columns='channel', values='line_total').fillna(0)
pivot_store.plot(kind='bar', ax=ax6, width=0.8, stacked=True, color=colors_channel[:len(pivot_store.columns)])
ax6.set_title('Sales by Store (Stacked by Channel)', fontsize=14, fontweight='bold', pad=10)
ax6.set_ylabel('Total Sales ($)', fontsize=11, fontweight='bold')
ax6.set_xlabel('Store ID', fontsize=11, fontweight='bold')
ax6.legend(title='Channel', loc='best', frameon=True, shadow=True)
ax6.tick_params(axis='x', rotation=0)
ax6.grid(axis='y', alpha=0.3)

# ------------------------------------------------------------------------
# SUBPLOT 7: Channel Market Share
# ------------------------------------------------------------------------
ax7 = plt.subplot(3, 3, 7)
transaction_count = unified_transactions.groupby('channel')['transaction_id'].nunique()
explode = [0.05 if i == transaction_count.idxmax() else 0 for i in transaction_count.index]
wedges7, texts7, autotexts7 = ax7.pie(transaction_count.values, labels=transaction_count.index,
                                        autopct='%1.1f%%', startangle=45, explode=explode,
                                        colors=colors_channel[:len(transaction_count)])
ax7.set_title('Transaction Count by Channel', fontsize=14, fontweight='bold', pad=10)
for autotext in autotexts7:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
    autotext.set_fontsize(10)

# ------------------------------------------------------------------------
# SUBPLOT 8: Sales Trend Over Time
# ------------------------------------------------------------------------
ax8 = plt.subplot(3, 3, 8)
unified_transactions['month_year'] = unified_transactions['datetime'].dt.to_period('M').astype(str)
monthly_sales = unified_transactions.groupby(['month_year', 'channel'])['line_total'].sum().reset_index()

for channel in monthly_sales['channel'].unique():
    channel_data = monthly_sales[monthly_sales['channel'] == channel]
    ax8.plot(channel_data['month_year'], channel_data['line_total'], 
             marker='o', linewidth=2.5, markersize=7, label=channel)

ax8.set_title('Monthly Sales Trend', fontsize=14, fontweight='bold', pad=10)
ax8.set_ylabel('Total Sales ($)', fontsize=11, fontweight='bold')
ax8.set_xlabel('Month', fontsize=11, fontweight='bold')
ax8.legend(loc='best', frameon=True, shadow=True)
ax8.tick_params(axis='x', rotation=45)
ax8.grid(alpha=0.3)

# ------------------------------------------------------------------------
# SUBPLOT 9: Average Transaction Value by Channel
# ------------------------------------------------------------------------
ax9 = plt.subplot(3, 3, 9)
avg_transaction = unified_transactions.groupby('channel')['line_total'].mean().sort_values(ascending=False)
bars9 = ax9.bar(avg_transaction.index, avg_transaction.values, color=colors_channel[:len(avg_transaction)])
ax9.set_title('Average Transaction Value by Channel', fontsize=14, fontweight='bold', pad=10)
ax9.set_ylabel('Avg Transaction ($)', fontsize=11, fontweight='bold')
ax9.set_xlabel('Channel', fontsize=11, fontweight='bold')
ax9.tick_params(axis='x', rotation=45)
ax9.grid(axis='y', alpha=0.3)

for bar in bars9:
    height = bar.get_height()
    ax9.text(bar.get_x() + bar.get_width()/2., height,
             f'${height:.2f}', ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('output/visualization_1_sales_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: visualization_1_sales_analysis.png")
plt.show()

# ============================================================================
# VISUALIZATION 2: LOYALTY VS NON-LOYALTY CUSTOMER BEHAVIOR
# ============================================================================

print("\n[STEP 3] Creating Visualization 2: Loyalty Analysis...\n")

fig2 = plt.figure(figsize=(20, 12))
fig2.suptitle('Coffee Haven: Loyalty vs Non-Loyalty Customer Behavior Analysis', 
              fontsize=20, fontweight='bold', y=0.995)

loyalty_colors = ['#95E1D3', '#F38181']  # Teal for Non-Loyalty, Coral for Loyalty

# ------------------------------------------------------------------------
# SUBPLOT 1: Total Sales - Loyalty vs Non-Loyalty
# ------------------------------------------------------------------------
ax1 = plt.subplot(3, 3, 1)
loyalty_sales = unified_transactions.groupby('is_loyalty')['line_total'].sum()
loyalty_sales = loyalty_sales.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
bars1 = ax1.bar(loyalty_sales.index, loyalty_sales.values, color=loyalty_colors, width=0.6)
ax1.set_title('Total Sales: Loyalty vs Non-Loyalty', fontsize=14, fontweight='bold', pad=10)
ax1.set_ylabel('Total Sales ($)', fontsize=11, fontweight='bold')
ax1.grid(axis='y', alpha=0.3)

for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             f'${height:,.0f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# ------------------------------------------------------------------------
# SUBPLOT 2: Average Transaction Value
# ------------------------------------------------------------------------
ax2 = plt.subplot(3, 3, 2)
avg_transaction = unified_transactions.groupby('is_loyalty')['line_total'].mean()
avg_transaction = avg_transaction.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
bars2 = ax2.bar(avg_transaction.index, avg_transaction.values, color=loyalty_colors, width=0.6)
ax2.set_title('Average Transaction Value', fontsize=14, fontweight='bold', pad=10)
ax2.set_ylabel('Avg Transaction ($)', fontsize=11, fontweight='bold')
ax2.grid(axis='y', alpha=0.3)

for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
             f'${height:.2f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# ------------------------------------------------------------------------
# SUBPLOT 3: Transaction Count
# ------------------------------------------------------------------------
ax3 = plt.subplot(3, 3, 3)
transaction_count = unified_transactions.groupby('is_loyalty')['transaction_id'].nunique()
transaction_count = transaction_count.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
wedges3, texts3, autotexts3 = ax3.pie(transaction_count.values, labels=transaction_count.index,
                                        autopct='%1.1f%%', startangle=90, colors=loyalty_colors)
ax3.set_title('Transaction Distribution', fontsize=14, fontweight='bold', pad=10)
for autotext in autotexts3:
    autotext.set_color('white')
    autotext.set_fontweight('bold')
    autotext.set_fontsize(11)

# ------------------------------------------------------------------------
# SUBPLOT 4: Channel Preference by Loyalty Status
# ------------------------------------------------------------------------
ax4 = plt.subplot(3, 3, 4)
channel_loyalty = unified_transactions.groupby(['is_loyalty', 'channel'])['transaction_id'].nunique().reset_index()
channel_loyalty['is_loyalty'] = channel_loyalty['is_loyalty'].map({False: 'Non-Loyalty', True: 'Loyalty'})
pivot_channel = channel_loyalty.pivot(index='channel', columns='is_loyalty', values='transaction_id').fillna(0)
pivot_channel.plot(kind='bar', ax=ax4, color=loyalty_colors, width=0.7)
ax4.set_title('Channel Preference by Loyalty Status', fontsize=14, fontweight='bold', pad=10)
ax4.set_ylabel('Number of Transactions', fontsize=11, fontweight='bold')
ax4.set_xlabel('Channel', fontsize=11, fontweight='bold')
ax4.legend(title='Customer Type', loc='best', frameon=True, shadow=True)
ax4.tick_params(axis='x', rotation=45)
ax4.grid(axis='y', alpha=0.3)

# ------------------------------------------------------------------------
# SUBPLOT 5: Average Spend per Customer
# ------------------------------------------------------------------------
ax5 = plt.subplot(3, 3, 5)
customer_spend = unified_transactions.groupby(['is_loyalty', 'loyalty_member_id'])['line_total'].sum().reset_index()
spend_by_loyalty = customer_spend.groupby('is_loyalty')['line_total'].mean()
spend_by_loyalty = spend_by_loyalty.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
bars5 = ax5.bar(spend_by_loyalty.index, spend_by_loyalty.values, color=loyalty_colors, width=0.6)
ax5.set_title('Average Spend per Customer', fontsize=14, fontweight='bold', pad=10)
ax5.set_ylabel('Avg Spend per Customer ($)', fontsize=11, fontweight='bold')
ax5.grid(axis='y', alpha=0.3)

for bar in bars5:
    height = bar.get_height()
    ax5.text(bar.get_x() + bar.get_width()/2., height,
             f'${height:.2f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# ------------------------------------------------------------------------
# SUBPLOT 6: Visit Frequency (Transactions per Customer)
# ------------------------------------------------------------------------
ax6 = plt.subplot(3, 3, 6)
visit_freq = unified_transactions.groupby(['is_loyalty', 'loyalty_member_id'])['transaction_id'].nunique().reset_index()
avg_visits = visit_freq.groupby('is_loyalty')['transaction_id'].mean()
avg_visits = avg_visits.rename(index={False: 'Non-Loyalty', True: 'Loyalty'})
bars6 = ax6.bar(avg_visits.index, avg_visits.values, color=loyalty_colors, width=0.6)
ax6.set_title('Average Visits per Customer', fontsize=14, fontweight='bold', pad=10)
ax6.set_ylabel('Avg Visits', fontsize=11, fontweight='bold')
ax6.grid(axis='y', alpha=0.3)

for bar in bars6:
    height = bar.get_height()
    ax6.text(bar.get_x() + bar.get_width()/2., height,
             f'{height:.2f}', ha='center', va='bottom', fontsize=11, fontweight='bold')

# ------------------------------------------------------------------------
# SUBPLOT 7: Product Category Preference
# ------------------------------------------------------------------------
ax7 = plt.subplot(3, 3, 7)
category_loyalty = unified_transactions.groupby(['is_loyalty', 'category'])['line_total'].sum().reset_index()
category_loyalty['is_loyalty'] = category_loyalty['is_loyalty'].map({False: 'Non-Loyalty', True: 'Loyalty'})
pivot_category = category_loyalty.pivot(index='category', columns='is_loyalty', values='line_total').fillna(0)
pivot_category.plot(kind='barh', ax=ax7, color=loyalty_colors, width=0.7)
ax7.set_title('Category Preference by Loyalty Status', fontsize=14, fontweight='bold', pad=10)
ax7.set_xlabel('Total Sales ($)', fontsize=11, fontweight='bold')
ax7.set_ylabel('Category', fontsize=11, fontweight='bold')
ax7.legend(title='Customer Type', loc='best', frameon=True, shadow=True)
ax7.grid(axis='x', alpha=0.3)

# ------------------------------------------------------------------------
# SUBPLOT 8: Spending Distribution (Box Plot)
# ------------------------------------------------------------------------
ax8 = plt.subplot(3, 3, 8)
spending_data = unified_transactions.copy()
spending_data['Customer Type'] = spending_data['is_loyalty'].map({False: 'Non-Loyalty', True: 'Loyalty'})
bp = ax8.boxplot([spending_data[spending_data['Customer Type'] == 'Non-Loyalty']['line_total'],
                   spending_data[spending_data['Customer Type'] == 'Loyalty']['line_total']],
                  labels=['Non-Loyalty', 'Loyalty'],
                  patch_artist=True,
                  medianprops=dict(color='red', linewidth=2),
                  widths=0.6)
for patch, color in zip(bp['boxes'], loyalty_colors):
    patch.set_facecolor(color)
ax8.set_title('Transaction Value Distribution', fontsize=14, fontweight='bold', pad=10)
ax8.set_ylabel('Transaction Value ($)', fontsize=11, fontweight='bold')
ax8.grid(axis='y', alpha=0.3)

# ------------------------------------------------------------------------
# SUBPLOT 9: Time-of-Day Preference
# ------------------------------------------------------------------------
ax9 = plt.subplot(3, 3, 9)
hourly_loyalty = unified_transactions.groupby(['hour', 'is_loyalty'])['transaction_id'].nunique().reset_index()
for loyalty_status, label, color in zip([False, True], ['Non-Loyalty', 'Loyalty'], loyalty_colors):
    data = hourly_loyalty[hourly_loyalty['is_loyalty'] == loyalty_status]
    ax9.plot(data['hour'], data['transaction_id'], marker='o', linewidth=2.5, 
             markersize=6, label=label, color=color)
ax9.set_title('Shopping Time Preference', fontsize=14, fontweight='bold', pad=10)
ax9.set_ylabel('Number of Transactions', fontsize=11, fontweight='bold')
ax9.set_xlabel('Hour of Day', fontsize=11, fontweight='bold')
ax9.legend(loc='best', frameon=True, shadow=True)
ax9.grid(alpha=0.3)
ax9.set_xticks(range(0, 24, 2))

plt.tight_layout()
plt.savefig('output/visualization_2_loyalty_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: visualization_2_loyalty_analysis.png")
plt.show()

print("\n" + "=" * 80)
print("VISUALIZATION COMPLETE!")
print("=" * 80)
print("\nGenerated Files:")
print("  1. visualization_1_sales_analysis.png - Sales by channel, store, product & time")
print("  2. visualization_2_loyalty_analysis.png - Loyalty vs non-loyalty behavior")
print("\nBoth visualizations are scientifically accurate and business-ready!")
print("=" * 80)