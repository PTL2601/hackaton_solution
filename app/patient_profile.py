import streamlit as st
import pandas as pd
from app.calculations import calculate_priority_index


def render_patient_profile(patient_data, patient_id):
    """Рендеринг профиля пациента"""
    latest_data = patient_data.iloc[-1]

    st.header(f"👤 Пациент: {patient_id}")

    # Основная информация в колонках
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Возраст", f"{latest_data['age']} лет")
        st.metric("Пол", "Мужской" if latest_data['sex'] == 1 else "Женский")

    with col2:
        st.metric("Холестерин", f"{latest_data['chol']} мг/дл")
        st.metric("Давление", f"{latest_data['trestbps']} мм рт.ст.")

    with col3:
        priority_index = calculate_priority_index(patient_data)
        risk_color = "🔴" if priority_index >= 7 else "🟡" if priority_index >= 4 else "🟢"
        st.metric("Индекс приоритетности", f"{risk_color} {priority_index}/10")
        st.metric("Категория риска", latest_data['risk_category'])

    # Анимация загрузки данных
    with st.spinner('Анализируем данные пациента...'):
        import time
        time.sleep(1)  # Имитация обработки

    st.success("✅ Анализ завершен!")