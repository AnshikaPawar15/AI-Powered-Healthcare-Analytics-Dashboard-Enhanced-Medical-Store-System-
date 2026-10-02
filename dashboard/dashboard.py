import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
import numpy as np
import os

# ------------------ ⚙️ PAGE CONFIG ------------------
st.set_page_config(
    page_title="MediSmart - Healthcare Analytics",
    page_icon="🏥",
    layout="wide"
)

# ------------------ 🎨 DARK STYLE ------------------
st.markdown("""
<style>
body { background-color: #0E1117; color: white; }
</style>
""", unsafe_allow_html=True)

# ------------------ 🏥 HEADER ------------------
st.markdown(
    "<h1 style='text-align: center; color: #4CAF50;'>MediSmart – AI-Powered Online Medicine Store & Analytics Dashboard</h1>",
    unsafe_allow_html=True
)

# ------------------ 📊 LOAD DATA (Robust Path) ------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(BASE_DIR, "..", "data", "sales.csv")
df = pd.read_csv(csv_path)

# ------------------ 🎛️ FILTERS ------------------
st.sidebar.header("🔎 Filters")

city = st.sidebar.selectbox("Select City", df["City"].unique())
medicine = st.sidebar.selectbox("Select Medicine", df["Medicine"].unique())

month_map = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12
}

months = list(month_map.keys())
selected_months = st.sidebar.multiselect("Select Months", months, default=months)

search = st.sidebar.text_input("🔍 Search Medicine")

# Apply filters
filtered_df = df.copy()
filtered_df = filtered_df[filtered_df["City"] == city]
filtered_df = filtered_df[filtered_df["Medicine"] == medicine]
filtered_df = filtered_df[filtered_df["Month"].isin(selected_months)]

if search:
    filtered_df = filtered_df[filtered_df["Medicine"].str.contains(search, case=False)]

# ------------------ 🗂️ TABS CREATION ------------------
tab1, tab2, tab3 = st.tabs([
    "📊 Overview & KPI",
    "🔮 Prediction & Insights",
    "🌍 Geographic Insights"
])

# ------------------ 📊 TAB 1: OVERVIEW & KPI ------------------
with tab1:
    st.subheader("📊 Key Performance Indicators")
    
    col1, col2, col3 = st.columns(3)
    col1.metric("💰 Total Sales", f"{df['Sales'].sum():,}")
    col2.metric("📈 Avg Sales", f"{df['Sales'].mean():.0f}")
    col3.metric("🏆 Max Sale", df['Sales'].max())

    st.markdown("---")

    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("📊 Sales Comparison across Cities")
        fig_bar = px.bar(df, x="Medicine", y="Sales", color="City", title="Medicine Sales by City Distribution")
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.subheader("🔥 Demand Heatmap")
        pivot = df.pivot_table(values="Sales", index="Medicine", columns="Month", aggfunc="sum")
        # Ensure months are sorted chronologically in heatmap pivot columns
        sorted_cols = [m for m in months if m in pivot.columns]
        pivot = pivot[sorted_cols]
        fig_heat = px.imshow(pivot, text_auto=True, color_continuous_scale="Viridis", title="Monthly Medicine Demand Intensity")
        st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown("---")

    col_anim_left, col_anim_right = st.columns([2, 1])
    with col_anim_left:
        st.subheader("🎬 Monthly Sales Progression")
        fig_anim = px.scatter(df, x="City", y="Sales",
                              size="Sales", color="Medicine",
                              animation_frame="Month",
                              title="Interactive Month-by-Month Animation")
        st.plotly_chart(fig_anim, use_container_width=True)
        
    with col_anim_right:
        st.subheader("📋 Active Filtered Data")
        st.dataframe(filtered_df, use_container_width=True)

# ------------------ 🔮 TAB 2: PREDICTION & INSIGHTS ------------------
with tab2:
    st.subheader("📈 Sales Trend & Prediction")
    
    if len(filtered_df) > 2:
        # Prevent pandas SettingWithCopyWarning
        pred_df = filtered_df.copy()
        pred_df["Month_num"] = pred_df["Month"].map(month_map)
        pred_df = pred_df.sort_values("Month_num")

        X = pred_df[["Month_num"]]
        y = pred_df["Sales"]

        model = LinearRegression()
        model.fit(X, y)

        future = np.array([[7], [8], [9], [10], [11], [12]])
        pred = model.predict(future)

        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=pred_df["Month_num"], y=y,
                                 mode='lines+markers', name='Actual History'))
        fig2.add_trace(go.Scatter(x=[7, 8, 9, 10, 11, 12], y=pred,
                                 mode='lines+markers', name='Linear Forecast'))
        fig2.update_layout(title="Sales History vs Linear Regression Projection", xaxis_title="Month Number (1-12)", yaxis_title="Sales Volume")
        st.plotly_chart(fig2, use_container_width=True)
        
        st.success(f"📈 Next Month (July) Sales Forecast Prediction: **{int(pred[0])} units**")
    else:
        st.warning("⚠️ **Insufficient data points to fit the ML prediction model.** Try selecting more months or resetting filter constraints to enable trend forecasting.")

    st.markdown("---")

    col_ins1, col_ins2 = st.columns(2)

    with col_ins1:
        st.subheader("🤖 Smart Recommendation Engine")
        disease = st.selectbox("Select Disease Category", df["Disease"].unique())
        matching_meds = df[df["Disease"] == disease]["Medicine"]
        if not matching_meds.empty:
            rec = matching_meds.mode()[0]
            st.success(f"💊 Recommended medicine choice for **{disease}**: **{rec}**")
        else:
            st.info("No recommendations cataloged for this disease category.")

        st.subheader("💡 Strategic Insights")
        top_med = df.groupby("Medicine")["Sales"].sum().idxmax()
        top_city = df.groupby("City")["Sales"].sum().idxmax()
        
        st.info(f"🏆 **Top Selling Medicine Overall**: {top_med}")
        st.info(f"🌆 **Highest Revenue City**: {top_city}")

    with col_ins2:
        st.subheader("🚨 Statistical Outliers Detector")
        mean_sales = df["Sales"].mean()
        std_sales = df["Sales"].std()
        outliers = df[df["Sales"] > mean_sales + 2 * std_sales]
        
        if not outliers.empty:
            st.dataframe(outliers, use_container_width=True)
            st.caption("Outliers defined as transactions exceeding 2 standard deviations from the mean sales threshold.")
        else:
            st.info("No transaction outliers detected.")
            
        st.subheader("📥 Export Dataset")
        st.download_button(
            label="📥 Download Filtered CSV Data",
            data=filtered_df.to_csv(index=False),
            file_name="filtered_healthcare_sales.csv",
            mime="text/csv"
        )

# ------------------ 🌍 TAB 3: GEOGRAPHIC INSIGHTS ------------------
with tab3:
    col_geo1, col_geo2 = st.columns([1, 1])

    with col_geo1:
        st.subheader("🌐 3D Dimensional Analytics")
        if not filtered_df.empty:
            fig3d = px.scatter_3d(
                filtered_df,
                x='Month',
                y='Medicine',
                z='Sales',
                color='Disease',
                size='Sales',
                title="3D Mapping: Month vs Medicine vs Sales Vol"
            )
            st.plotly_chart(fig3d, use_container_width=True)
        else:
            st.info("Select filters with matching historical records to load 3D scatter visuals.")

    with col_geo2:
        st.subheader("🌍 Regional Demand Distribution")
        fig_map = px.scatter_mapbox(
            df,
            lat="Lat",
            lon="Lon",
            color="Medicine",
            size="Sales",
            hover_name="City",
            zoom=4,
            height=600,
            size_max=30,
            title="Geographic Sales Heat Distribution"
        )
        fig_map.update_layout(mapbox_style="open-street-map")
        st.plotly_chart(fig_map, use_container_width=True)

# ------------------ FOOTER ------------------
st.markdown("---")
st.markdown("<p style='text-align:center; color:gray;'>🚀 Optimized AI Healthcare Analytics Portal | Built for Data Science Integration</p>", unsafe_allow_html=True)