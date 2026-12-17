import calendar
import streamlit as st
import plotly.express as px
from utils import load_data, kpis
   
df = load_data()
latest = df['order_year'].max()
this_year = df[df['order_year'] == latest]
last_year = df[df['order_year'] == latest - 1]
now, before = kpis(this_year), kpis(last_year)

st.title('How is the business performing?')
st.caption(f'Superstore orders, {latest} compared with {latest - 1}. '
           f'The small charts in the cards show {latest} month by month.')

# KPI band -- the 5-second test: four numbers, each with its change and trend

# - Build only the KPI band (`st.columns(3)`, `border=True`):
#   - share of sales sold at a discount (`discount > 0`)
#   - margin on discounted lines, with the gap to full-price lines as the delta
#   - number of loss-making order lines

monthly = (this_year.assign(
    sales_with_discount=this_year['sales'].where(this_year['discount'] > 0, 0))
    .groupby('order_month').agg(
        sales=('sales', 'sum'),
        sales_with_discount=('sales_with_discount', 'sum'),
        profit=('profit', 'sum'),
        orders=('order_id', 'nunique')))
monthly['margin'] = monthly['profit'] / monthly['sales']
monthly['discount_share'] = monthly['sales_with_discount'] / monthly['sales']


margin_change = (now['margin'] - before['margin']) * 100        # percentage points


c1, c2, c3 = st.columns(3)
discount_share = monthly['sales_with_discount'].sum() / now['sales']
discounted_lines = this_year[this_year['discount'] > 0]
full_price_lines = this_year[this_year['discount'] == 0]
discounted_margin = discounted_lines['profit'].sum() / discounted_lines['sales'].sum()
full_price_margin = full_price_lines['profit'].sum() / full_price_lines['sales'].sum()
margin_gap = (discounted_margin - full_price_margin) * 100
loss_line_count = this_year['profit'].lt(0).sum()


c1.metric('Sales sold at a discount', f'{discount_share:.1%}',
          border=True, height='stretch',
          chart_data=monthly['discount_share'], chart_type='area')
c2.metric('Margin on discounted lines', f'{discounted_margin:.1%}',
          f'{margin_gap:+.1f} pts vs full-price', delta_color='normal',
          border=True, height='stretch', chart_type='area')
c3.metric('Loss-making order lines', f'{loss_line_count:,}',
          border=True, height='stretch')