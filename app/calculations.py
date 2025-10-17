import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta


def calculate_trends(patient_data, parameter):
    """Расчет трендов показателей пациента"""
    if len(patient_data) < 2:
        return "Недостаточно данных"

    try:
        dates = patient_data['visit_date'].values.astype(np.int64) // 10 ** 9
        values = patient_data[parameter].values

        # Линейная регрессия для определения тренда
        model = LinearRegression()
        model.fit(dates.reshape(-1, 1), values)

        slope = model.coef_[0]

        if slope > 0.1:
            return "📈 Растет"
        elif slope < -0.1:
            return "📉 Снижается"
        else:
            return "➡️ Стабильный"
    except Exception as e:
        return f"Ошибка анализа: {str(e)}"


def generate_recommendations(patient_data):
    """Генерация персонализированных рекомендаций"""
    latest = patient_data.iloc[-1]
    recommendations = []

    # Анализ холестерина
    if latest['chol'] > 240:
        recommendations.append({
            'type': '⚠️ Высокий риск',
            'message': 'Уровень холестерина критически высокий. Рекомендуется консультация кардиолога и назначение статинов.',
            'priority': 'high'
        })

    # Анализ давления
    if latest['trestbps'] > 140:
        recommendations.append({
            'type': '🩺 Контроль давления',
            'message': 'Артериальное давление повышено. Рекомендуется ежедневный мониторинг и коррекция терапии.',
            'priority': 'medium'
        })

    # Анализ сахара в крови
    if latest['fbs'] == 1:
        recommendations.append({
            'type': '🍭 Контроль сахара',
            'message': 'Повышенный уровень сахара натощак. Рекомендуется контроль глюкозы и консультация эндокринолога.',
            'priority': 'medium'
        })

    # Анализ возраста и факторов риска
    if latest['age'] > 60 and latest['chol'] > 200:
        recommendations.append({
            'type': '👴 Возрастной риск',
            'message': 'Сочетание возраста и повышенного холестерина требует усиленного наблюдения.',
            'priority': 'medium'
        })

    # Рекомендация по следующему визиту
    last_visit = latest['visit_date']
    if latest['risk_category'] == 'Высокий':
        next_visit = last_visit + timedelta(days=90)
        visit_msg = f'Рекомендуемая дата следующего осмотра: {next_visit.strftime("%d.%m.%Y")} (высокий риск)'
    else:
        next_visit = last_visit + timedelta(days=180)
        visit_msg = f'Рекомендуемая дата следующего осмотра: {next_visit.strftime("%d.%m.%Y")}'

    recommendations.append({
        'type': '📅 Следующий визит',
        'message': visit_msg,
        'priority': 'low'
    })

    # Сортируем по приоритету: high -> medium -> low
    priority_order = {'high': 0, 'medium': 1, 'low': 2}
    return sorted(recommendations, key=lambda x: priority_order[x['priority']])


def calculate_priority_index(patient_data):
    """Расчет индекса приоритетности наблюдения"""
    latest = patient_data.iloc[-1]

    priority_score = 0

    # Возрастной фактор
    if latest['age'] > 65:
        priority_score += 3
    elif latest['age'] > 55:
        priority_score += 2
    elif latest['age'] > 45:
        priority_score += 1

    # Медицинские показатели
    if latest['chol'] > 240: priority_score += 2
    if latest['trestbps'] > 140: priority_score += 2
    if latest['oldpeak'] > 2: priority_score += 3
    if latest['target'] == 1: priority_score += 4
    if latest['fbs'] == 1: priority_score += 1  # Добавил фактор сахара

    # Динамика
    if len(patient_data) > 1:
        chol_change = patient_data['chol'].iloc[-1] - patient_data['chol'].iloc[-2]
        if chol_change > 10: priority_score += 2

    return min(priority_score, 10)  # Нормализация до 10 баллов


def analyze_patient_dynamics(patient_data):
    """Анализ динамики показателей пациента"""
    analysis = {}

    if len(patient_data) < 2:
        return {"error": "Недостаточно данных для анализа"}

    try:
        # Анализ холестерина
        chol_trend = patient_data['chol'].iloc[-1] - patient_data['chol'].iloc[0]
        analysis['chol_trend'] = {
            'change': chol_trend,
            'direction': 'рост' if chol_trend > 0 else 'снижение' if chol_trend < 0 else 'стабильно',
            'percent': round((chol_trend / patient_data['chol'].iloc[0]) * 100, 2),
            'status': 'danger' if chol_trend > 20 else 'warning' if chol_trend > 0 else 'success'
        }

        # Анализ давления
        bp_trend = patient_data['trestbps'].iloc[-1] - patient_data['trestbps'].iloc[0]
        analysis['bp_trend'] = {
            'change': bp_trend,
            'direction': 'рост' if bp_trend > 0 else 'снижение' if bp_trend < 0 else 'стабильно',
            'status': 'danger' if bp_trend > 10 else 'warning' if bp_trend > 0 else 'success'
        }

        # Анализ пульса
        pulse_trend = patient_data['thalach'].iloc[-1] - patient_data['thalach'].iloc[0]
        analysis['pulse_trend'] = {
            'change': pulse_trend,
            'direction': 'рост' if pulse_trend > 0 else 'снижение' if pulse_trend < 0 else 'стабильно'
        }

        # Анализ частоты визитов
        visit_dates = patient_data['visit_date']
        time_span = (visit_dates.max() - visit_dates.min()).days
        avg_visit_interval = time_span / len(patient_data) if len(patient_data) > 1 else 0

        analysis['visit_pattern'] = {
            'total_visits': len(patient_data),
            'time_span_days': time_span,
            'avg_interval_days': round(avg_visit_interval, 1),
            'visit_frequency': 'часто' if avg_visit_interval < 60 else 'нормально' if avg_visit_interval < 120 else 'редко'
        }

    except Exception as e:
        analysis['error'] = f"Ошибка при анализе динамики: {str(e)}"

    return analysis


def get_risk_factors(patient_data):
    """Выявление факторов риска"""
    latest = patient_data.iloc[-1]
    risk_factors = []

    if latest['age'] > 60:
        risk_factors.append({"factor": "👴 Возраст старше 60 лет", "severity": "medium"})
    elif latest['age'] > 50:
        risk_factors.append({"factor": "👨‍🦳 Возраст 50-60 лет", "severity": "low"})

    if latest['chol'] > 240:
        risk_factors.append({"factor": "🩸 Высокий холестерин (>240)", "severity": "high"})
    elif latest['chol'] > 200:
        risk_factors.append({"factor": "🩸 Умеренный холестерин (200-240)", "severity": "medium"})

    if latest['trestbps'] > 140:
        risk_factors.append({"factor": "💓 Повышенное давление (>140)", "severity": "high"})
    elif latest['trestbps'] > 130:
        risk_factors.append({"factor": "💓 Пограничное давление (130-140)", "severity": "medium"})

    if latest['fbs'] == 1:
        risk_factors.append({"factor": "🍭 Повышенный сахар крови", "severity": "high"})

    if latest['oldpeak'] > 2:
        risk_factors.append({"factor": "❤️ Высокий показатель ST депрессии", "severity": "high"})
    elif latest['oldpeak'] > 1:
        risk_factors.append({"factor": "❤️ Умеренный показатель ST депрессии", "severity": "medium"})

    if latest['target'] == 1:
        risk_factors.append({"factor": "⚠️ Диагностирована ИБС", "severity": "high"})

    if latest['exang'] == 1:
        risk_factors.append({"factor": "🏃‍♂️ Стенокардия напряжения", "severity": "medium"})

    # Сортируем по severity: high -> medium -> low
    severity_order = {'high': 0, 'medium': 1, 'low': 2}
    return sorted(risk_factors, key=lambda x: severity_order[x['severity']])


def get_patient_summary(patient_data):
    """Краткая сводка по пациенту"""
    latest = patient_data.iloc[-1]
    analysis = analyze_patient_dynamics(patient_data)
    risk_factors = get_risk_factors(patient_data)
    priority = calculate_priority_index(patient_data)

    summary = {
        'patient_id': latest['patient_id'],
        'age': latest['age'],
        'last_visit': latest['visit_date'],
        'total_visits': len(patient_data),
        'priority_index': priority,
        'risk_category': latest['risk_category'],
        'high_risk_factors': len([rf for rf in risk_factors if rf['severity'] == 'high']),
        'trends': analysis,
        'key_metrics': {
            'chol': latest['chol'],
            'trestbps': latest['trestbps'],
            'thalach': latest['thalach'],
            'oldpeak': latest['oldpeak']
        }
    }

    return summary