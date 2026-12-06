import streamlit as st
import os
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from price_tracker.database import Database
from price_tracker.utils import is_valid_url
from price_tracker.scraper import scrape_product

load_dotenv()

with st.spinner("Loading database..."):
    db = Database(os.getenv("POSTGRES_URL"))
 
# Set up sidebar
with st.sidebar:
    st.title("Add New Product")
    product_url = st.text_input("Product URL")
    email = st.text_input("Email for price alerts")
    add_button = st.button("Add Product")
    if add_button:
        if not product_url:
            st.error("Please enter a product URL")
        elif not is_valid_url(product_url):
            st.error("Please enter a valid URL")
        elif not email or "@" not in email:
            st.error("Please enter a valid email")
        else:
            removed = db.add_product(product_url)
            for old_url in removed:
                st.info(f"Tracking limit reached. Removed oldest product: {old_url}")
            db.add_alert(product_url, email)
            with st.spinner("Added product to database. Scraping product data....."):
                product_data = scrape_product(product_url)
                db.add_price(product_data)
            st.success("Product is now being tracked!")
 
# Main content
st.title("Price Tracker Dashboard")
st.markdown("## Tracked Products")

products = db.get_all_products()
for product in products:
    price_history = db.get_price_history(product.url)
    if price_history:
        df = pd.DataFrame(
            [
                {
                    "timestamp": ph.timestamp, "price": ph.price, "name": ph.name
                }
                for ph in price_history
            ]
        )
        with st.expander(df["name"][0], expanded=False):
            st.markdown("---")
            col1, col2 = st.columns([1, 3])
            with col1:
                if price_history[0].image_url:
                    st.image(price_history[0].image_url, width=200)
                st.metric(
                    label="Current Price",
                    value=f"{price_history[0].price}"
                )
            with col2:
                fig = px.line(
                    df,
                    x="timestamp",
                    y="price",
                    title=None,
                    markers=True
                )
                fig.update_layout(
                    xaxis_title=None,
                    yaxis_title="Price",
                    showlegend=False,
                    margin=dict(l=0, r=0, t=0, b=0),
                    height=300,
                )
                fig.update_xaxes(tickformat="%Y-%m-%d %H:%M", tickangle=45)
                fig.update_yaxes(tickprefix=f"{price_history[0].currency} ", tickformat=".2f")
                st.plotly_chart(fig, use_container_width=True)