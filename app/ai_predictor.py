# app/components/ai_predictor.py
import streamlit as st
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
import numpy as np


def ai_risk_predictor(df, patient_data):
    """AI-модель для прогнозирования сердечно-сосудистых рисков"""

    # Подготовка данных для обучения
    features = ['age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 'restecg',
                'thalach', 'exang', 'oldpeak', 'slope', 'ca', 'thal']

    X = df[features]
    y = df['target']

    # Обучение модели
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X, y)

    # Прогноз для текущего пациента
    latest = patient_data.iloc[-1][features].values.reshape(1, -1)
    probability = model.predict_proba(latest)[0][1]

    return probability


def render_ai_predictor(df, patient_data):
    """Визуализация AI-предсказателя"""

    st.markdown("---")
    st.subheader("🤖 AI Risk Predictor")

    with st.expander("🔮 Прогноз развития сердечно-сосудистых заболеваний", expanded=True):
        risk_probability = ai_risk_predictor(df, patient_data)

        # Анимированный прогресс-бар
        progress_html = f"""
        <div style="background: linear-gradient(90deg, #4ECDC4 {risk_probability * 100}%, #f0f2f6 {risk_probability * 100}%); 
                    height: 30px; border-radius: 15px; margin: 10px 0; position: relative;">
            <div style="position: absolute; width: 100%; text-align: center; color: {'white' if risk_probability > 0.5 else 'black'}; 
                        font-weight: bold; line-height: 30px;">
                Вероятность: {risk_probability * 100:.1f}%
            </div>
        </div>
        """
        st.markdown(progress_html, unsafe_allow_html=True)

        # Интерпретация результата
        if risk_probability > 0.7:
            st.error("🚨 Высокий риск! Требуется срочная консультация кардиолога")
        elif risk_probability > 0.4:
            st.warning("⚠️ Средний риск. Рекомендуется усиленное наблюдение")
        else:
            st.success("✅ Низкий риск. Продолжайте профилактические мероприятия")