import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_loader import load_data
from utils import format_currency, format_quantity

# Set page config
st.set_page_config(layout="wide", page_title="의약품 시장 대시보드")

# Load Data
@st.cache_data
def get_data():
    file_path = r'c:\Users\User\ubist\D1 Sales 측정치기간ATC제품종별_new.xlsx'
    df = load_data(file_path)
    return df

df = get_data()

if df.empty:
    st.error("데이터 로드 실패.")
    st.stop()

st.title("💊 의약품 전체 시장 현황 대시보드")

# Common Filters Helper
def get_year_and_metric_filters(key_prefix):
    """
    Returns selected years and metric type (Amount/Qty/Both).
    """
    col1, col2 = st.columns(2)
    with col1:
        # Year Multi-select
        all_years = list(range(2021, 2027))
        selected_years = st.multiselect(
            "연도 선택 (다중 선택 가능)",
            all_years,
            default=[2024],
            key=f"{key_prefix}_years"
        )
    with col2:
        # Metric Type
        metric_type = st.radio(
            "조회 항목 선택",
            ["처방조제액(Amount)", "처방량(Qty)", "모두 보기"],
            index=0,
            horizontal=True,
            key=f"{key_prefix}_metric"
        )
    return selected_years, metric_type

def filter_dataframe(df, source, drug_type, hosp_type, search_query=None):
    temp_df = df.copy()
    if source:
        temp_df = temp_df[temp_df['Source_Type'].isin(source)]
    if drug_type:
        temp_df = temp_df[temp_df['Drug_Type'].isin(drug_type)]
    if hosp_type:
        temp_df = temp_df[temp_df['Hospital_Type'].isin(hosp_type)]
    if search_query:
         temp_df = temp_df[
            temp_df['Product'].str.contains(search_query, case=False, na=False) |
            temp_df['Seller'].str.contains(search_query, case=False, na=False) |
            temp_df['Manufacturer'].str.contains(search_query, case=False, na=False)
        ]
    return temp_df

# Tabs
tab1, tab2, tab3 = st.tabs(["📊 전체 시장 개요 (Overview)", "🏢 업체별 분석 (Player)", "📋 제품 리스트 (Product)"])

# --- Tab 1: Overview ---
with tab1:
    st.header("전체 시장 개요")
    
    # Filters
    with st.expander("필터 설정", expanded=True):
        t1_years, t1_metric = get_year_and_metric_filters("t1")
        
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            t1_source = st.multiselect("국내/외자 구분", df['Source_Type'].unique(), key="t1_source")
        with col_f2:
            t1_drug_type = st.multiselect("제품 구분 (일반/전문)", df['Drug_Type'].unique(), key="t1_type")
        with col_f3:
            t1_hosp_type = st.multiselect("요양기관 종별", df['Hospital_Type'].unique(), key="t1_hosp")

    # Apply Filters
    t1_df = filter_dataframe(df, t1_source, t1_drug_type, t1_hosp_type)
    
    # Calculate Total Metrics for selected years
    if not t1_years:
        st.warning("연도를 선택해주세요.")
    else:
        # Total metrics (Sum of all selected years)
        total_sales = sum([t1_df[f"{y}_Amount"].sum() for y in t1_years])
        total_qty = sum([t1_df[f"{y}_Qty"].sum() for y in t1_years])
        
        col1, col2, col3 = st.columns(3)
        col1.metric(f"선택 연도 총 처방액 ({', '.join(map(str, t1_years))})", format_currency(total_sales))
        col2.metric(f"선택 연도 총 처방량 ({', '.join(map(str, t1_years))})", format_quantity(total_qty))
        col3.metric("검색된 제품 수", f"{len(t1_df):,.0f} 개")
        
        st.divider()
        
        # Charts - Yearly Trend (Standard bar/line chart for full range 2021-2026 regardless of selection, or just selected?)
        # Requirements imply "Yearly multi-select creates separate columns". 
        # But for trends, showing the full timeline is usually better. 
        # However, to be consistent with "Filter", let's show selected years in the chart.
        
        st.subheader("연도별 트렌드")
        
        # Prepare data for chart
        chart_data = []
        for y in t1_years: # Only selected years
             chart_data.append({
                 'Year': str(y),
                 'Sales Amount': t1_df[f"{y}_Amount"].sum(),
                 'Quantity': t1_df[f"{y}_Qty"].sum()
             })
        chart_df = pd.DataFrame(chart_data)
        
        if not chart_df.empty:
            fig = go.Figure()
            
            # Conditionally add traces
            show_amount = "Amount" in t1_metric or "모두" in t1_metric
            show_qty = "Qty" in t1_metric or "모두" in t1_metric
            
            if show_amount:
                # If specific years selected, user wants "cumulative sum" on bar graph? 
                # User said: "Current filter ... only shows last year. Change to cumulative sum when selecting all"
                # This suggests simpler bar chart behavior is fine, just ensure it covers selected years.
                fig.add_trace(go.Bar(x=chart_df['Year'], y=chart_df['Sales Amount'], name='처방조제액(억원)', yaxis='y'))
            
            if show_qty:
                fig.add_trace(go.Scatter(x=chart_df['Year'], y=chart_df['Quantity'], name='처방량', yaxis='y2', mode='lines+markers'))
            
            fig.update_layout(
                title="연도별 실적 트렌드",
                yaxis=dict(title='처방조제액(억원)', showgrid=False) if show_amount else None,
                yaxis2=dict(title='처방량', overlaying='y', side='right', showgrid=False) if show_qty else None,
                barmode='group'
            )
            st.plotly_chart(fig, use_container_width=True)

# --- Tab 2: Player Analysis ---
with tab2:
    st.header("업체별 분석")
    
    with st.expander("필터 설정", expanded=True):
        t2_years, t2_metric = get_year_and_metric_filters("t2")
        
        col_p1, col_p2, col_p3 = st.columns(3)
        with col_p1:
            t2_source = st.multiselect("국내/외자 구분", df['Source_Type'].unique(), key="t2_source")
        with col_p2:
            t2_drug_type = st.multiselect("제품 구분", df['Drug_Type'].unique(), key="t2_type")
        with col_p3:
            # Combine Seller and Manufacturer for picklist
            all_players = sorted(pd.concat([df['Seller'], df['Manufacturer']]).unique().tolist())
            t2_search = st.multiselect("업체명 검색 (판매사/제조사)", all_players, key="t2_search")
            
    # Apply Filters
    t2_df = df.copy()
    if t2_source: t2_df = t2_df[t2_df['Source_Type'].isin(t2_source)]
    if t2_drug_type: t2_df = t2_df[t2_df['Drug_Type'].isin(t2_drug_type)]
    if t2_search:
        # Check if selected players are in EITHER Seller OR Manufacturer
        # Since t2_search is a list, we check isin
        t2_df = t2_df[
            t2_df['Seller'].isin(t2_search) |
            t2_df['Manufacturer'].isin(t2_search)
        ]
    
    if t2_years:
        col_a, col_b = st.columns(2)
        
        # Prepare columns to sum/display
        amt_cols = [f"{y}_Amount" for y in t2_years]
        qty_cols = [f"{y}_Qty" for y in t2_years]
        
        show_amount = "Amount" in t2_metric or "모두" in t2_metric
        show_qty = "Qty" in t2_metric or "모두" in t2_metric
        
        target_cols = []
        if show_amount: target_cols += amt_cols
        if show_qty: target_cols += qty_cols
        
        if not target_cols:
            st.warning("조회할 항목(처방액/처방량)을 선택하세요.")
            st.stop()

        # Helper to pivot/group
        def get_top_players(group_col, data_df, measure_cols):
             # Sum selected years for ranking purposes (or rank by latest?)
             # Let's rank by sum of selected years Amount
             ranking_series = data_df[amt_cols].sum(axis=1) if amt_cols else data_df[qty_cols].sum(axis=1)
             
             # Groupby
             grouped = data_df.groupby(group_col)[measure_cols].sum()
             
             # Add a Total column for sorting
             grouped['Total_Sort'] = grouped[amt_cols].sum(axis=1) if amt_cols else grouped[qty_cols].sum(axis=1)
             
             return grouped.sort_values('Total_Sort', ascending=False).head(10).drop(columns=['Total_Sort'])

        # Formatter for Player Analysis
        player_formatter = {}
        if show_amount:
            for col in amt_cols: player_formatter[col] = "{:,.1f}"
        if show_qty:
            for col in qty_cols: player_formatter[col] = "{:,.0f}"

        with col_a:
            st.subheader(f"상위 10대 판매사")
            top_sellers = get_top_players('Seller', t2_df, target_cols)
            st.dataframe(top_sellers.style.format(player_formatter), use_container_width=True)
            # Create a simple chart for the Total of selected years
            total_S = top_sellers.sum(axis=1) # Sum of displayed columns might not make sense if mixing Amt/Qty?
            # It's better to show just the primary metric sum in chart
            st.bar_chart(top_sellers[amt_cols].sum(axis=1) if show_amount else top_sellers[qty_cols].sum(axis=1))

        with col_b:
            st.subheader(f"상위 10대 제조사")
            top_mfg = get_top_players('Manufacturer', t2_df, target_cols)
            st.dataframe(top_mfg.style.format(player_formatter), use_container_width=True)
            st.bar_chart(top_mfg[amt_cols].sum(axis=1) if show_amount else top_mfg[qty_cols].sum(axis=1))

# --- Tab 3: Product List ---
with tab3:
    st.header("제품 리스트 (상세)")
    
    with st.expander("필터 및 검색", expanded=True):
        t3_years, t3_metric = get_year_and_metric_filters("t3")
        
        col_l1, col_l2, col_l3 = st.columns(3)
        with col_l1:
            t3_search = st.text_input("제품명 검색", key="t3_product_search")
        with col_l2:
            # Seller Picklist
            all_sellers = sorted(df['Seller'].unique().tolist())
            t3_seller_search = st.multiselect("업체명 검색", all_sellers, key="t3_seller_search")
        with col_l3:
            # Sort option?
            pass
            
        col_l4, col_l5 = st.columns(2)
        with col_l4:
            # Ingredient Picklist
            all_ingredients = sorted(df['Ingredient'].dropna().unique().tolist())
            t3_ing_search = st.multiselect("성분명 검색", all_ingredients, key="t3_ing_search")
        with col_l5:
            t3_atc_search = st.text_input("ATC 코드 검색", key="t3_atc_search")
            
    # Advanced Filtering
    t3_df = df.copy()
    if t3_search:
        t3_df = t3_df[t3_df['Product'].str.contains(t3_search, case=False, na=False)]
    if t3_seller_search:
        t3_df = t3_df[t3_df['Seller'].isin(t3_seller_search)]
    if t3_ing_search:
        t3_df = t3_df[t3_df['Ingredient'].isin(t3_ing_search)]
    if t3_atc_search:
        t3_df = t3_df[t3_df['ATC_Code'].str.contains(t3_atc_search, case=False, na=False)]
        
    # Columns to aggregte
    amt_cols = [f"{y}_Amount" for y in t3_years]
    qty_cols = [f"{y}_Qty" for y in t3_years]
    
    # Aggregation
    group_cols = ['Product', 'Seller', 'Manufacturer', 'KFDA_Code', 'Source_Type', 'Drug_Type', 'Ingredient', 'ATC_Code', 'Strength']
    actual_group_cols = [c for c in group_cols if c in t3_df.columns]
    
    # Values to sum: include ALL years just in case, but display only selected
    all_num_cols = [c for c in t3_df.columns if '_Amount' in c or '_Qty' in c]
    
    if not t3_df.empty:
        agg_df = t3_df.groupby(actual_group_cols)[all_num_cols].sum().reset_index()
    else:
        agg_df = pd.DataFrame(columns=actual_group_cols + all_num_cols)
        
    st.subheader("제품 상세 내역")
    
    if not t3_years:
        st.warning("연도를 선택해주세요.")
    else:
        # Determine columns to display
        show_amount = "Amount" in t3_metric or "모두" in t3_metric
        show_qty = "Qty" in t3_metric or "모두" in t3_metric
        
        display_metrics = []
        # Interleave columns: 2022 Amount, 2022 Qty, 2023 Amount, 2023 Qty...
        for y in t3_years:
            if show_amount: display_metrics.append(f"{y}_Amount")
            if show_qty: display_metrics.append(f"{y}_Qty")
        
        base_cols = ['Product', 'Seller', 'Manufacturer', 'Ingredient', 'ATC_Code', 'Strength']
        final_cols = base_cols + display_metrics
        
        # Sort by the last selected year Amoutn (or sum?)
        # Default sort: Sum of selected years amounts
        if show_amount and amt_cols:
            agg_df['Sort_Key'] = agg_df[amt_cols].sum(axis=1)
            agg_df = agg_df.sort_values(by='Sort_Key', ascending=False)
        
        # Prepare formatter dictionary
        formatter = {}
        for col in display_metrics:
            formatter[col] = "{:,.1f}" if show_amount else "{:,.0f}"
            
        st.dataframe(
            agg_df[final_cols].style.format(formatter),
            use_container_width=True
        )

