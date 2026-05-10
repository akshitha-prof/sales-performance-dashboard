"""
Sales Performance Dashboard
Author: Akshitha Deshagouni
Tools: Python, Pandas, Matplotlib, Seaborn
Description: End-to-end sales analysis with business insights
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# 1. GENERATE REALISTIC SALES DATASET
# ─────────────────────────────────────────────
np.random.seed(42)

regions     = ['North', 'South', 'East', 'West']
categories  = ['Electronics', 'Clothing', 'Furniture', 'Groceries', 'Sports']
channels    = ['Online', 'In-Store', 'Mobile App']
months      = pd.date_range('2023-01-01', '2024-12-31', freq='ME')

rows = []
for _ in range(2000):
    month      = np.random.choice(months)
    region     = np.random.choice(regions)
    category   = np.random.choice(categories)
    channel    = np.random.choice(channels)
    units      = np.random.randint(1, 50)
    unit_price = np.random.uniform(10, 500)
    discount   = np.random.choice([0, 0.05, 0.10, 0.15, 0.20])
    revenue    = round(units * unit_price * (1 - discount), 2)
    cost       = round(revenue * np.random.uniform(0.4, 0.7), 2)
    profit     = round(revenue - cost, 2)
    rows.append([month, region, category, channel, units, round(unit_price,2), discount, revenue, cost, profit])

df = pd.DataFrame(rows, columns=[
    'Date','Region','Category','Channel','Units_Sold',
    'Unit_Price','Discount','Revenue','Cost','Profit'
])
df['Month']        = df['Date'].dt.to_period('M')
df['Quarter']      = df['Date'].dt.to_period('Q')
df['Year']         = df['Date'].dt.year
df['Profit_Margin']= round((df['Profit'] / df['Revenue']) * 100, 2)

# Save Power BI ready CSV
df.to_csv('/home/claude/sales_dashboard/sales_data.csv', index=False)
print("✅ Dataset created — 2000 rows")

# ─────────────────────────────────────────────
# 2. BUSINESS INSIGHTS
# ─────────────────────────────────────────────
print("\n" + "="*55)
print("         SALES PERFORMANCE BUSINESS INSIGHTS")
print("="*55)

total_rev    = df['Revenue'].sum()
total_profit = df['Profit'].sum()
avg_margin   = df['Profit_Margin'].mean()
print(f"\n📌 Total Revenue    : ₹{total_rev:,.0f}")
print(f"📌 Total Profit     : ₹{total_profit:,.0f}")
print(f"📌 Avg Profit Margin: {avg_margin:.1f}%")

best_region   = df.groupby('Region')['Revenue'].sum().idxmax()
best_category = df.groupby('Category')['Revenue'].sum().idxmax()
best_channel  = df.groupby('Channel')['Revenue'].sum().idxmax()
print(f"\n🏆 Top Region   : {best_region}")
print(f"🏆 Top Category : {best_category}")
print(f"🏆 Top Channel  : {best_channel}")

low_margin_cat = df.groupby('Category')['Profit_Margin'].mean().idxmin()
print(f"\n⚠️  Lowest Margin Category: {low_margin_cat} — needs pricing review")

q_rev = df.groupby('Quarter')['Revenue'].sum()
worst_q = q_rev.idxmin()
print(f"⚠️  Weakest Quarter: {worst_q} — ₹{q_rev[worst_q]:,.0f} revenue")

# ─────────────────────────────────────────────
# 3. DASHBOARD VISUALIZATIONS
# ─────────────────────────────────────────────
plt.style.use('seaborn-v0_8-whitegrid')
colors = ['#2196F3','#4CAF50','#FF9800','#E91E63','#9C27B0']
fig = plt.figure(figsize=(20, 14))
fig.suptitle('Sales Performance Dashboard — 2023–2024', fontsize=18, fontweight='bold', y=0.98)

# Chart 1 — Monthly Revenue Trend
ax1 = fig.add_subplot(3, 3, 1)
monthly = df.groupby('Month')['Revenue'].sum().reset_index()
monthly['Month_str'] = monthly['Month'].astype(str)
ax1.plot(monthly['Month_str'], monthly['Revenue'], color='#2196F3', linewidth=2.5, marker='o', markersize=4)
ax1.fill_between(range(len(monthly)), monthly['Revenue'], alpha=0.15, color='#2196F3')
ax1.set_title('Monthly Revenue Trend', fontweight='bold')
ax1.set_ylabel('Revenue (₹)')
ax1.set_xticks(range(0, len(monthly), 3))
ax1.set_xticklabels(monthly['Month_str'][::3], rotation=45, ha='right', fontsize=8)

# Chart 2 — Revenue by Region
ax2 = fig.add_subplot(3, 3, 2)
reg = df.groupby('Region')['Revenue'].sum().sort_values(ascending=True)
bars = ax2.barh(reg.index, reg.values, color=colors[:4])
ax2.set_title('Revenue by Region', fontweight='bold')
ax2.set_xlabel('Revenue (₹)')
for bar, val in zip(bars, reg.values):
    ax2.text(val + 5000, bar.get_y() + bar.get_height()/2,
             f'₹{val:,.0f}', va='center', fontsize=8)

# Chart 3 — Revenue by Category
ax3 = fig.add_subplot(3, 3, 3)
cat_rev = df.groupby('Category')['Revenue'].sum().sort_values(ascending=False)
ax3.bar(cat_rev.index, cat_rev.values, color=colors)
ax3.set_title('Revenue by Category', fontweight='bold')
ax3.set_ylabel('Revenue (₹)')
ax3.set_xticklabels(cat_rev.index, rotation=20, ha='right', fontsize=8)

# Chart 4 — Profit Margin by Category
ax4 = fig.add_subplot(3, 3, 4)
margin = df.groupby('Category')['Profit_Margin'].mean().sort_values(ascending=False)
bar_colors = ['#4CAF50' if v >= avg_margin else '#F44336' for v in margin.values]
ax4.bar(margin.index, margin.values, color=bar_colors)
ax4.axhline(avg_margin, color='black', linestyle='--', linewidth=1.2, label=f'Avg: {avg_margin:.1f}%')
ax4.set_title('Avg Profit Margin by Category', fontweight='bold')
ax4.set_ylabel('Margin (%)')
ax4.legend(fontsize=8)
ax4.set_xticklabels(margin.index, rotation=20, ha='right', fontsize=8)

# Chart 5 — Sales Channel Split
ax5 = fig.add_subplot(3, 3, 5)
channel_rev = df.groupby('Channel')['Revenue'].sum()
wedges, texts, autotexts = ax5.pie(channel_rev, labels=channel_rev.index,
                                    autopct='%1.1f%%', colors=colors[:3],
                                    startangle=90, pctdistance=0.8)
ax5.set_title('Revenue by Sales Channel', fontweight='bold')

# Chart 6 — Quarterly Revenue
ax6 = fig.add_subplot(3, 3, 6)
q_data = df.groupby(['Quarter','Year'])['Revenue'].sum().reset_index()
q2023  = q_data[q_data['Year']==2023]['Revenue'].values
q2024  = q_data[q_data['Year']==2024]['Revenue'].values
x      = np.arange(min(len(q2023), len(q2024)))
w      = 0.35
ax6.bar(x - w/2, q2023[:len(x)], w, label='2023', color='#2196F3')
ax6.bar(x + w/2, q2024[:len(x)], w, label='2024', color='#4CAF50')
ax6.set_title('Quarterly Revenue: 2023 vs 2024', fontweight='bold')
ax6.set_ylabel('Revenue (₹)')
ax6.set_xticks(x)
ax6.set_xticklabels([f'Q{i+1}' for i in x])
ax6.legend()

# Chart 7 — Discount vs Profit Margin
ax7 = fig.add_subplot(3, 3, 7)
disc_grp = df.groupby('Discount')['Profit_Margin'].mean().reset_index()
ax7.bar([str(int(d*100))+'%' for d in disc_grp['Discount']],
        disc_grp['Profit_Margin'], color='#FF9800')
ax7.set_title('Discount Rate vs Avg Profit Margin', fontweight='bold')
ax7.set_xlabel('Discount (%)')
ax7.set_ylabel('Avg Margin (%)')

# Chart 8 — Top 5 Revenue Months
ax8 = fig.add_subplot(3, 3, 8)
top5 = df.groupby('Month')['Revenue'].sum().nlargest(5).reset_index()
top5['Month_str'] = top5['Month'].astype(str)
ax8.barh(top5['Month_str'], top5['Revenue'], color='#9C27B0')
ax8.set_title('Top 5 Revenue Months', fontweight='bold')
ax8.set_xlabel('Revenue (₹)')

# Chart 9 — Region × Category Heatmap
ax9 = fig.add_subplot(3, 3, 9)
pivot = df.pivot_table(values='Revenue', index='Region', columns='Category', aggfunc='sum')
sns.heatmap(pivot, ax=ax9, cmap='YlOrRd', fmt='.0f', annot=True,
            annot_kws={'size':7}, linewidths=0.5, cbar=False)
ax9.set_title('Revenue Heatmap: Region × Category', fontweight='bold')
ax9.set_xlabel('')

plt.tight_layout()
plt.savefig('/home/claude/sales_dashboard/sales_dashboard.png', dpi=150, bbox_inches='tight')
plt.close()
print("\n✅ Dashboard saved — sales_dashboard.png")

# ─────────────────────────────────────────────
# 4. SUMMARY REPORT
# ─────────────────────────────────────────────
report = df.groupby(['Region','Category']).agg(
    Total_Revenue=('Revenue','sum'),
    Total_Profit=('Profit','sum'),
    Avg_Margin=('Profit_Margin','mean'),
    Units_Sold=('Units_Sold','sum')
).round(2).reset_index()
report.to_csv('/home/claude/sales_dashboard/summary_report.csv', index=False)
print("✅ Summary report saved — summary_report.csv")
print("\n🎯 All files ready for GitHub upload!")
