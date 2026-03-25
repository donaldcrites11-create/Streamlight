import streamlit as st
import pandas as pd
import plotly.express as px
import base64
import os

# Налаштування сторінки
st.set_page_config(page_title="Аналітика Prozorro", layout="wide")

# --- ФУНКЦІЯ ДЛЯ ВСТАНОВЛЕННЯ ФОНУ ---
def set_background(image_file):
    if os.path.exists(image_file):
        with open(image_file, "rb") as f:
            encoded_string = base64.b64encode(f.read()).decode()
        
        css = f"""
        <style>
        .stApp {{
            background-image: url(data:image/png;base64,{encoded_string});
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        /* Прибрали .stMarkdown звідси. Тепер фон буде лише у таблиць та метрик */
        .stDataFrame, .stMetric {{
            background-color: rgba(0, 0, 0, 0.5);
            padding: 10px;
            border-radius: 10px;
        }}
        </style>
        """
        st.markdown(css, unsafe_allow_html=True)

set_background("фон-сайту.png")

# --- ВІДЦЕНТРОВАНИЙ ЗАГОЛОВОК ІЗ ВЛАСНИМ ФОНОМ ---
# Тепер темний фон прописаний прямо всередині HTML-тегу h1
st.markdown("<h1 style='text-align: center; background-color: rgba(0,0,0,0.5); padding: 10px; border-radius: 10px;'>📊 Порівняльна аналітика державних закупівель (Prozorro)</h1>", unsafe_allow_html=True)

# --- ДАНІ ТА ЛОГІКА ---
@st.cache_data
def load_data():
    data = {
        'Замовник': ['Міністерство оборони', 'МОЗ', 'Київська ОДА', 'Міністерство оборони', 'Львівська міська рада', 'ДП Енергоатом', 'Хмельницька ОДА'],
        'Регіон': ['Київ', 'Київ', 'Київська область', 'Київ', 'Львівська область', 'Київ', 'Хмельницька область'],
        'Категорія': ['Одяг', 'Медичне обладнання', 'Ремонт доріг', 'Медичне обладнання', 'Ремонт доріг', 'Паливо', 'Ремонт доріг'],
        'Сума_контракту': [8000000, 5000000, 3200000, 1500000, 1200000, 15000000, 2500000],
        'Кількість_учасників': [8, 5, 2, 3, 4, 10, 3]
    }
    return pd.DataFrame(data)

df = load_data()

# Бічна панель (Sidebar)
st.sidebar.header("⚙️ Фільтри")
selected_customers = st.sidebar.multiselect("Замовник", options=df['Замовник'].unique(), default=df['Замовник'].unique())
selected_regions = st.sidebar.multiselect("Регіон", options=df['Регіон'].unique(), default=df['Регіон'].unique())
selected_categories = st.sidebar.multiselect("Категорія", options=df['Категорія'].unique(), default=df['Категорія'].unique())

filtered_df = df[
    (df['Замовник'].isin(selected_customers)) &
    (df['Регіон'].isin(selected_regions)) &
    (df['Категорія'].isin(selected_categories))
]

# Основна частина
if not filtered_df.empty:
    total_sum = filtered_df['Сума_контракту'].sum()
    avg_competition = filtered_df['Кількість_учасників'].mean()

    col1, col2 = st.columns(2)
    col1.metric("💰 Загальна сума контрактів (грн)", f"{total_sum:,.2f}")
    col2.metric("👥 Середня конкуренція (учасників)", f"{avg_competition:.2f}")

    # Це просто горизонтальна лінія без товстої рамки навколо
    st.markdown("---")
    
    # Додали фон прямо сюди у підзаголовок
    st.markdown("<h3 style='text-align: center; background-color: rgba(0,0,0,0.5); padding: 10px; border-radius: 10px;'>📈 Порівняння сум контрактів (Замовник + Категорія)</h3>", unsafe_allow_html=True)
    
    grouped_df = filtered_df.groupby(['Замовник', 'Категорія'], as_index=False)['Сума_контракту'].sum()
    
    fig = px.bar(
        grouped_df, 
        x='Замовник', 
        y='Сума_контракту', 
        color='Категорія', 
        barmode='group',
        text_auto='.2s'
    )
    
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", 
        plot_bgcolor="rgba(0,0,0,0)", 
        font_color="white",
        autosize=True,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    fig.update_traces(textfont_size=12, textangle=0, textposition="outside", cliponaxis=False)
    
    st.plotly_chart(fig, use_container_width=True)

    # І сюди теж додали фон точково
    st.markdown("<h3 style='text-align: center; background-color: rgba(0,0,0,0.5); padding: 10px; border-radius: 10px;'>📄 Детальні дані</h3>", unsafe_allow_html=True)
    st.dataframe(filtered_df, use_container_width=True)
else:
    st.info("За обраними фільтрами немає даних. Спробуйте змінити параметри пошуку.")