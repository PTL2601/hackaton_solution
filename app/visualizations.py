import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


def create_timeline(patient_data):
    """Создание интерактивной временной шкалы"""
    fig = go.Figure()

    # Добавление точек визитов
    fig.add_trace(go.Scatter(
        x=patient_data['visit_date'],
        y=[1] * len(patient_data),
        mode='markers+text',
        marker=dict(size=20, color='#FF6B6B'),
        text=[f"Визит {i + 1}" for i in range(len(patient_data))],
        textposition="top center",
        name="Визиты"
    ))

    # Линия тренда холестерина
    fig.add_trace(go.Scatter(
        x=patient_data['visit_date'],
        y=patient_data['chol'] / 100,  # Нормализация для отображения
        mode='lines+markers',
        line=dict(color='#4ECDC4', width=3),
        name="Холестерин (норм.)",
        yaxis="y2"
    ))

    fig.update_layout(
        title="🕒 Хронология визитов и динамика холестерина",
        xaxis_title="Дата визита",
        yaxis=dict(visible=False),
        yaxis2=dict(
            title="Холестерин (норм.)",
            overlaying='y',
            side='right'
        ),
        height=300,
        showlegend=True
    )

    return fig


def create_health_radar(patient_data):
    """Создание радиарной диаграммы показателей здоровья"""
    latest = patient_data.iloc[-1]

    categories = ['Холестерин', 'Давление', 'Возрастной риск', 'ИБС риск', 'Физическая нагрузка']

    values = [
        min(latest['chol'] / 300, 1),  # Нормализация
        min(latest['trestbps'] / 200, 1),
        min(latest['age'] / 80, 1),
        latest['target'] * 1.0,
        min(latest['thalach'] / 200, 1)
    ]

    fig = go.Figure(data=go.Scatterpolar(
        r=values + [values[0]],  # Замыкаем диаграмму
        theta=categories + [categories[0]],
        fill='toself',
        fillcolor='rgba(78, 205, 196, 0.5)',
        line=dict(color='#4ECDC4')
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 1])
        ),
        showlegend=False,
        title="📊 Профиль здоровья пациента",
        height=300
    )

    return fig