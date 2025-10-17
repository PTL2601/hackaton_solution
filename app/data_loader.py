import pandas as pd
import streamlit as st
import os


@st.cache_data
def load_data():
    """Загрузка и предобработка данных"""
    # Правильный путь к данным из папки app
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'original_data.csv')

    df = pd.read_csv(data_path)

    # Преобразование даты
    df['visit_date'] = pd.to_datetime(df['visit_date'])

    # Расчет возраста на момент визита
    df['current_age'] = df['age']

    # Определение статуса риска
    df['risk_category'] = df.apply(calculate_risk_category, axis=1)

    return df


def calculate_risk_category(row):
    """Расчет категории риска на основе множества факторов"""
    risk_score = 0

    # Факторы риска
    if row['age'] > 60: risk_score += 2
    if row['chol'] > 240: risk_score += 2
    if row['trestbps'] > 140: risk_score += 1
    if row['fbs'] == 1: risk_score += 1
    if row['oldpeak'] > 2: risk_score += 2
    if row['target'] == 1: risk_score += 3

    if risk_score >= 6:
        return "Высокий"
    elif risk_score >= 3:
        return "Средний"
    else:
        return "Низкий"