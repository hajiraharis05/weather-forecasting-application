
import streamlit as st
import requests
import pandas as pd

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="SkyCast | Weather Dashboard",
    page_icon="🌤️",
    layout="wide"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #eef4ff, #f8faff);
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    .hero {
        background: linear-gradient(120deg, #142d4e, #286090);
        padding: 35px;
        border-radius: 22px;
        color: white;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white;
        font-size: 42px;
        margin-bottom: 5px;
    }

    .hero p {
        color: #dceaff;
        font-size: 16px;
    }

    .weather-card {
        background: white;
        padding: 22px;
        border-radius: 18px;
        border: 1px solid #e2eaf5;
        box-shadow: 0 5px 18px rgba(30, 60, 100, 0.06);
        margin-bottom: 12px;
    }

    .weather-card h3 {
        color: #253b53;
        font-size: 17px;
    }

    .weather-card p {
        color: #64748b;
    }

    .temperature {
        font-size: 48px;
        font-weight: 700;
        color: #193b62;
    }

    .section-title {
        color: #193b62;
        font-size: 23px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 17px;
        border-radius: 15px;
        border: 1px solid #e2eaf5;
    }

    .stButton button {
        background: #245783;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 9px 22px;
    }

    .stButton button:hover {
        background: #173d60;
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- WEATHER DESCRIPTIONS ----------------

def get_weather_description(code):

    descriptions = {
        0: ("Clear Sky", "☀️"),
        1: ("Mainly Clear", "🌤️"),
        2: ("Partly Cloudy", "⛅"),
        3: ("Overcast", "☁️"),
        45: ("Foggy", "🌫️"),
        48: ("Rime Fog", "🌫️"),
        51: ("Light Drizzle", "🌦️"),
        53: ("Moderate Drizzle", "🌦️"),
        55: ("Heavy Drizzle", "🌧️"),
        61: ("Light Rain", "🌧️"),
        63: ("Moderate Rain", "🌧️"),
        65: ("Heavy Rain", "🌧️"),
        71: ("Light Snow", "🌨️"),
        73: ("Moderate Snow", "🌨️"),
        75: ("Heavy Snow", "❄️"),
        80: ("Rain Showers", "🌦️"),
        81: ("Moderate Showers", "🌧️"),
        82: ("Heavy Showers", "⛈️"),
        95: ("Thunderstorm", "⛈️"),
        96: ("Thunderstorm with Hail", "⛈️"),
        99: ("Severe Thunderstorm", "⛈️")
    }

    return descriptions.get(code, ("Unknown", "🌡️"))


# ---------------- CITY SEARCH ----------------

def get_city_coordinates(city):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 10,
        "language": "en",
        "format": "json",
        "countryCode": "IN"
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    data = response.json()

    return data.get("results", [])


# ---------------- WEATHER API ----------------

def get_weather(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "weather_code",
            "wind_speed_10m"
        ],
        "daily": [
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_probability_max",
            "sunrise",
            "sunset"
        ],
        "timezone": "auto",
        "forecast_days": 7
    }

    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()

    return response.json()


# ---------------- DASHBOARD HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🌤️ SkyCast</h1>
    <p>Your personal weather dashboard.</p>
    <p>Explore real-time weather conditions and forecasts for cities across India.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- CITY INPUT ----------------

st.markdown('<div class="section-title">📍 Find Your City</div>',
            unsafe_allow_html=True)

with st.form("city_search"):
    city = st.text_input(
        "Enter an Indian city",
        placeholder="Example: Kochi, Kollam, Bengaluru..."
    )

    search_button = st.form_submit_button("Search Weather")

if search_button:

    if not city.strip():
        st.warning("Please enter a city name.")

    else:
        try:
            with st.spinner("Searching for your city..."):
                places = get_city_coordinates(city.strip())

            # Keep only Indian locations
            places = [
                place for place in places
                if place.get("country_code") == "IN"
            ]

            if places:
                st.session_state["places"] = places
                st.session_state["searched_city"] = city.strip()
            else:
                st.session_state.pop("places", None)
                st.error("No matching Indian city found. Try another name.")

        except requests.RequestException as error:
            st.error(f"Unable to search for the city: {error}")


# ---------------- SELECT CITY ----------------

if st.session_state.get("places"):

    places = st.session_state["places"]

    place_labels = [
        f'{place["name"]}, {place.get("admin1", "India")}, India'
        for place in places
    ]

    selected_index = st.selectbox(
        "Select the correct location",
        range(len(places)),
        format_func=lambda index: place_labels[index]
    )

    selected_place = places[selected_index]

    if st.button("Get Weather Forecast"):

        try:
            with st.spinner("Fetching weather information..."):

                weather = get_weather(
                    selected_place["latitude"],
                    selected_place["longitude"]
                )

            st.session_state["weather"] = weather
            st.session_state["selected_place"] = selected_place

        except requests.RequestException as error:
            st.error(f"Unable to fetch weather information: {error}")


# ---------------- DISPLAY WEATHER ----------------

if st.session_state.get("weather"):

    weather = st.session_state["weather"]
    place = st.session_state["selected_place"]

    current = weather["current"]
    daily = weather["daily"]

    description, icon = get_weather_description(
        current["weather_code"]
    )

    st.markdown("---")

    st.markdown(
        f'<div class="section-title">Weather in {place["name"]}</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f'{place.get("admin1", "India")}, {place.get("country", "India")}'
    )

    # Current weather card

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown(f"""
        <div class="weather-card">
            <h3>Current Weather</h3>
            <div style="font-size:55px;">{icon}</div>
            <div class="temperature">
                {current["temperature_2m"]}°C
            </div>
            <p>{description}</p>
            <p>Feels like {current["apparent_temperature"]}°C</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown(
            '<div class="section-title">Weather Details</div>',
            unsafe_allow_html=True
        )

        metric1, metric2 = st.columns(2)
        metric3, metric4 = st.columns(2)

        metric1.metric(
            "Humidity",
            f'{current["relative_humidity_2m"]}%'
        )

        metric2.metric(
            "Wind Speed",
            f'{current["wind_speed_10m"]} km/h'
        )

        metric3.metric(
            "Maximum Temperature",
            f'{daily["temperature_2m_max"][0]}°C'
        )

        metric4.metric(
            "Minimum Temperature",
            f'{daily["temperature_2m_min"][0]}°C'
        )

    # Sunrise and sunset

    st.markdown(
        '<div class="section-title">🌅 Sunrise & Sunset</div>',
        unsafe_allow_html=True
    )

    sunrise_col, sunset_col = st.columns(2)

    sunrise_col.metric(
        "Sunrise",
        daily["sunrise"][0].split("T")[1]
    )

    sunset_col.metric(
        "Sunset",
        daily["sunset"][0].split("T")[1]
    )

    # Seven-day forecast

    st.markdown(
        '<div class="section-title">📅 7-Day Forecast</div>',
        unsafe_allow_html=True
    )

    forecast_data = []

    for i in range(7):

        forecast_description, forecast_icon = get_weather_description(
            daily["weather_code"][i]
        )

        forecast_data.append({
            "Date": daily["time"][i],
            "Weather": f"{forecast_icon} {forecast_description}",
            "Max Temp (°C)": daily["temperature_2m_max"][i],
            "Min Temp (°C)": daily["temperature_2m_min"][i],
            "Rain Chance (%)": daily["precipitation_probability_max"][i]
        })

    forecast_df = pd.DataFrame(forecast_data)

    st.dataframe(
        forecast_df,
        use_container_width=True,
        hide_index=True
    )

    # Temperature chart

    st.markdown(
        '<div class="section-title">📈 Temperature Trends</div>',
        unsafe_allow_html=True
    )

    chart_data = pd.DataFrame({
        "Date": daily["time"],
        "Maximum Temperature": daily["temperature_2m_max"],
        "Minimum Temperature": daily["temperature_2m_min"]
    })

    chart_data = chart_data.set_index("Date")

    st.line_chart(chart_data)

    st.caption(
        "Weather data provided by Open-Meteo. "
        "Forecasts are estimates and may change."
    )
