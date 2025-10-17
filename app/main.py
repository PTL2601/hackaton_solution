import streamlit as st
import pandas as pd
import sys
import os

# Добавляем папку app в путь для импорта
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Настройка страницы
st.set_page_config(
    page_title="ForceStaff MedVision",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Загрузка CSS для анимаций
def load_css():
    st.markdown("""
    <style>
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }

    .fade-in {
        animation: fadeIn 1s ease-in;
    }

    .metric-card {
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin: 10px 0;
        border: 1px solid #ddd;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    .high-risk { background: linear-gradient(45deg, #FF6B6B, #FF8E53); }
    .medium-risk { background: linear-gradient(45deg, #4ECDC4, #44A08D); }
    .low-risk { background: linear-gradient(45deg, #556270, #4ECDC4); }

    .risk-factor-high { color: #FF6B6B; font-weight: bold; }
    .risk-factor-medium { color: #FFA726; font-weight: bold; }
    .risk-factor-low { color: #4ECDC4; }
    </style>
    """, unsafe_allow_html=True)


def main():
    load_css()

    st.sidebar.title("❤️ ForceStaff MedVision")
    st.sidebar.markdown("**Цифровой профиль пациента**")
    st.sidebar.markdown("---")

    try:
        # АБСОЛЮТНЫЕ ИМПОРТЫ из той же папки
        from calculations import analyze_patient_dynamics, get_risk_factors, calculate_trends, generate_recommendations, \
            calculate_priority_index
        from data_loader import load_data
        from patient_profile import render_patient_profile
        from visualizations import create_timeline, create_health_radar
        from ai_predictor import render_ai_predictor

        # Загрузка данных
        df = load_data()

        # Выбор пациента
        patient_ids = df['patient_id'].unique()
        selected_patient = st.sidebar.selectbox("Выберите пациента:", patient_ids)

        # Фильтрация данных пациента
        patient_data = df[df['patient_id'] == selected_patient].sort_values('visit_date')

        # Основной интерфейс
        st.title("🩺 Цифровой профиль пациента")
        st.markdown("---")

        # Верхняя панель с ключевой информацией
        render_patient_profile(patient_data, selected_patient)

        # Визуализации в колонках
        col1, col2 = st.columns(2)

        with col1:
            st.plotly_chart(create_timeline(patient_data), use_container_width=True)

        with col2:
            st.plotly_chart(create_health_radar(patient_data), use_container_width=True)

        # AI Predictor
        render_ai_predictor(df, patient_data)

        # Аналитика и факторы риска
        st.subheader("🎯 Анализ факторов риска")

        try:
            risk_factors = get_risk_factors(patient_data)
            if risk_factors:
                for factor in risk_factors:
                    severity_class = f"risk-factor-{factor['severity']}"
                    st.markdown(f'<div class="{severity_class}">• {factor["factor"]}</div>', unsafe_allow_html=True)
            else:
                st.success("✅ Значительные факторы риска не выявлены")
        except Exception as e:
            st.warning(f"Не удалось проанализировать факторы риска: {e}")

        # Динамика показателей
        st.subheader("📈 Динамика показателей")

        try:
            analysis = analyze_patient_dynamics(patient_data)

            if 'error' not in analysis:
                col1, col2, col3 = st.columns(3)

                with col1:
                    if 'chol_trend' in analysis:
                        chol = analysis['chol_trend']
                        st.metric(
                            "Холестерин",
                            f"{chol['direction']} ({chol['change']:+.1f})",
                            f"{chol['percent']:+.1f}%"
                        )

                with col2:
                    if 'bp_trend' in analysis:
                        bp = analysis['bp_trend']
                        st.metric(
                            "Давление",
                            f"{bp['direction']} ({bp['change']:+.1f})"
                        )

                with col3:
                    if 'visit_pattern' in analysis:
                        visits = analysis['visit_pattern']
                        st.metric(
                            "Частота визитов",
                            f"{visits['visit_frequency']}",
                            f"в среднем {visits['avg_interval_days']} дней"
                        )
            else:
                st.info(analysis['error'])
        except Exception as e:
            st.warning(f"Не удалось проанализировать динамику: {e}")

        # Рекомендации
        st.subheader("💡 Рекомендации и аналитика")

        try:
            recommendations = generate_recommendations(patient_data)

            for rec in recommendations:
                priority_class = ""
                if rec['priority'] == 'high':
                    priority_class = "high-risk"
                elif rec['priority'] == 'medium':
                    priority_class = "medium-risk"
                else:
                    priority_class = "low-risk"

                with st.container():
                    st.markdown(f"""
                    <div class="fade-in">
                        <div class="metric-card {priority_class}">
                            <h4>{rec['type']}</h4>
                            <p>{rec['message']}</p>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        except Exception as e:
            st.warning(f"Не удалось сгенерировать рекомендации: {e}")

        # Детальная аналитика
        st.subheader("📊 Детальный анализ показателей")

        metrics_col1, metrics_col2, metrics_col3 = st.columns(3)

        with metrics_col1:
            try:
                st.metric("Тренд холестерина", calculate_trends(patient_data, 'chol'))
                st.metric("Тренд давления", calculate_trends(patient_data, 'trestbps'))
            except Exception as e:
                st.error(f"Ошибка анализа трендов: {e}")

        with metrics_col2:
            st.metric("Макс. пульс", f"{patient_data['thalach'].max()} уд/мин")
            st.metric("Статус ИБС", "✅ Наблюдается" if patient_data['target'].max() == 1 else "❌ Не наблюдается")

        with metrics_col3:
            st.metric("Количество визитов", len(patient_data))
            last_visit = patient_data['visit_date'].max()
            st.metric("Последний визит", last_visit.strftime("%d.%m.%Y"))

    except Exception as e:
        st.error(f"Произошла ошибка при загрузке приложения: {e}")
        st.info("Пожалуйста, проверьте наличие файла данных и правильность структуры проекта")


if __name__ == "__main__":
    main()