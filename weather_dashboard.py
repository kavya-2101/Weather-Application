import streamlit as st
import requests
import plotly.graph_objects as go

API_KEY = "287ad89f6ae314ed735960950e37bd9c"
BASE_URL = "http://api.openweathermap.org/data/2.5/"


def get_current_weather(city, unit):
    url = f"{BASE_URL}weather?q={city}&appid={API_KEY}&units={unit}"
    return requests.get(url).json()

def get_forecast(city, unit):
    url = f"{BASE_URL}forecast?q={city}&appid={API_KEY}&units={unit}"
    return requests.get(url).json()

def plot_forecast_chart(forecast, temp_symbol, dark_mode=False):
    temps = [entry['main']['temp'] for entry in forecast['list']]
    dates = [entry['dt_txt'] for entry in forecast['list']]

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=dates, y=temps, mode='lines+markers', name=f'Temp ({temp_symbol})'))
    fig.update_layout(
        title='5-Day Temperature Forecast',
        xaxis_title='Date',
        yaxis_title=f'Temperature ({temp_symbol})',
        xaxis_tickangle=-45,
        template='plotly_dark' if dark_mode else 'plotly'
    )
    return fig

def set_theme(theme_mode):
    if theme_mode == 'dark':
        st.markdown("""
            <style>
            .main, .stApp {
                background-color: #121212;
                color: white;
            }
            </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <style>
            .main, .stApp {
                background-color: #ffffff;
                color: black;
            }
            </style>
        """, unsafe_allow_html=True)

st.set_page_config(page_title="Live Weather Dashboard", layout="wide")

st.title("🌦️ Live Weather Dashboard")

if 'theme' not in st.session_state:
    st.session_state['theme'] = 'light'

theme = st.radio("Choose Theme:", ['🌞 Light','🌚 Dark'], index=0 if st.session_state['theme'] == 'light' else 1)
st.session_state['theme'] = 'light' if 'Light' in theme else 'dark'
dark_mode = st.session_state['theme'] == 'dark'
set_theme(st.session_state['theme'])


unit = st.selectbox("Select temperature unit:", ("Celsius (°C)", "Fahrenheit (°F)"))
unit_param = "metric" if "Celsius" in unit else "imperial"
temp_symbol = "°C" if unit_param == "metric" else "°F"


cities = st.text_input("Enter city names (comma separated):","Vijayawada").split(',')

for city in cities:
    city = city.strip()
    if not city:
        continue

    weather = get_current_weather(city, unit_param)
    if weather.get("cod") != 200:
        st.error(f"❌ Couldn't fetch data for '{city}'")
        continue

    col1, col2 = st.columns(2)
    with col1:
        st.subheader(f"📍 {weather['name']}, {weather['sys']['country']}")
        st.metric("🌡️ Temperature", f"{weather['main']['temp']} {temp_symbol}")
        st.metric("💧 Humidity", f"{weather['main']['humidity']}%")
        st.metric("🌥️ Condition", weather['weather'][0]['description'].title())

    forecast = get_forecast(city, unit_param)
    if forecast.get("cod") == "200":
        fig = plot_forecast_chart(forecast, temp_symbol, dark_mode)
        with col2:
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning(f"No forecast data available for {city}")
