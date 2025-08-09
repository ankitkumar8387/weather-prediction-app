from datetime import datetime
import pyowm
import streamlit as st
from matplotlib import dates
import matplotlib.pyplot as plt

api_key = "7c1e7611d3baaeae02f42002ae6b3849"
sign = u"\N{DEGREE SIGN}"
owm = pyowm.OWM(api_key)
mgr = owm.weather_manager()

st.title("Weather Forecaster")
st.write("##")

st.write("### Enter the city name, choose a Temperature unit and a graph type from the bottom:")

location = st.text_input("Name of The City :", "")
units = st.selectbox("Select Temperature Unit: ", ('celsius', 'fahrenheit'))
graph = st.selectbox("Select Graph Type:", ('Bar Graph', 'Line Graph'))

degree = 'C' if units == 'celsius' else 'F'


def get_temperature():
    forecaster = mgr.forecast_at_place(location, '3h')
    forecast = forecaster.forecast

    days, dates_list, temp_min, temp_max = [], [], [], []
    for weather in forecast:
        day = datetime.utcfromtimestamp(weather.reference_time())
        date = day.date()
        if date not in dates_list:
            dates_list.append(date)
            temp_min.append(None)
            temp_max.append(None)
            days.append(date)
        temp = weather.temperature(unit=units)['temp']
        if temp_min[-1] is None or temp < temp_min[-1]:
            temp_min[-1] = temp
        if temp_max[-1] is None or temp > temp_max[-1]:
            temp_max[-1] = temp
    return days, temp_min, temp_max


def plot_bar_graph_temp():
    days, temp_min, temp_max = get_temperature()
    days_num = dates.date2num(days)

    fig, ax = plt.subplots()
    ax.bar(days_num - 0.25, temp_min, width=0.5, color='#42bff4', label='Min')
    ax.bar(days_num + 0.25, temp_max, width=0.5, color='#ff5349', label='Max')
    ax.set_xlabel('Day')
    ax.set_ylabel(f'Temperature({sign}{degree})')
    ax.set_title("Weekly Forecast")
    ax.legend(fontsize='x-small')

    ax.set_xticks(days_num)
    ax.xaxis.set_major_formatter(dates.DateFormatter('%m/%d'))

    # Labels on bars
    for bars in ax.containers:
        ax.bar_label(bars, fmt=lambda x: f"{int(x)}{sign}", label_type='edge', color='white')

    st.pyplot(fig)


def plot_line_graph_temp():
    days, temp_min, temp_max = get_temperature()
    days_num = dates.date2num(days)

    fig, ax = plt.subplots()
    ax.plot(days_num, temp_min, label='Min', color='#42bff4', marker='o')
    ax.plot(days_num, temp_max, label='Max', color='#ff5349', marker='o')
    ax.set_xlabel('Day')
    ax.set_ylabel(f'Temperature({sign}{degree})')
    ax.set_title("Weekly Forecast")
    ax.legend(fontsize='x-small')

    ax.set_xticks(days_num)
    ax.xaxis.set_major_formatter(dates.DateFormatter('%m/%d'))

    st.pyplot(fig)


def weather_forcast():
    obs = mgr.weather_at_place(location)
    weather = obs.weather
    icon = weather.weather_icon_url(size='4x')

    temp = weather.temperature(unit=units)['temp']
    temp_felt = weather.temperature(unit=units)['feels_like']
    st.image(icon, caption=(weather.detailed_status).title())
    st.markdown(f"## 🌡️ Temperature: **{round(temp)}{sign}{degree}**")
    st.write(f"### Feels Like: {round(temp_felt)}{sign}{degree}")

    st.write(f"### ☁️ Clouds Coverage: {weather.clouds}%")
    st.write(f"### 💨 Wind Speed: {weather.wind()['speed']}m/s")
    st.write(f"### 💧 Humidity: {weather.humidity}%")
    st.write(f"### ⏲️ Pressure: {weather.pressure['press']}mBar")
    st.write(f"### 🛣️ Visibility: {weather.visibility(unit='kilometers')}km")


def upcoming_weather_alert():
    forecaster = mgr.forecast_at_place(location, '3h')
    flag = 0
    st.write("_____________________________________")
    st.title("Upcoming Weather Alerts")
    if forecaster.will_have_clouds():
        st.write("### - Cloud Alert ⛅")
        flag += 1
    if forecaster.will_have_rain():
        st.write("### - Rain Alert 🌧️")
        flag += 1
    if forecaster.will_have_snow():
        st.write("### - Snow Alert ❄️")
        flag += 1
    if forecaster.will_have_hurricane():
        st.write("### - Hurricane Alert 🌀")
        flag += 1
    if forecaster.will_have_tornado():
        st.write("### - Tornado Alert 🌪️")
        flag += 1
    if forecaster.will_have_fog():
        st.write("### - Fog Alert 🌫️")
        flag += 1
    if forecaster.will_have_storm():
        st.write("### - Storm Alert 🌩️")
        flag += 1
    if flag == 0:
        st.write("### No Upcoming Alerts!")


def sunrise_sunset():
    st.write("_____________________________________")
    st.title("Sunrise and Sunset")
    obs = mgr.weather_at_place(location)
    weather = obs.weather

    sunrise_unix = datetime.fromtimestamp(int(weather.sunrise_time()))
    sunset_unix = datetime.fromtimestamp(int(weather.sunset_time()))

    st.write(f"#### Sunrise Date: {sunrise_unix.date()}")
    st.write(f"### --Sunrise Time: {sunrise_unix.time()}")
    st.write(f"#### Sunset Date: {sunset_unix.date()}")
    st.write(f"### --Sunset Time: {sunset_unix.time()}")


def get_humidity():
    days, dates_list, humidity_max = [], [], []
    forecaster = mgr.forecast_at_place(location, '3h')
    forecast = forecaster.forecast

    for weather in forecast:
        day = datetime.utcfromtimestamp(weather.reference_time())
        date = day.date()
        if date not in dates_list:
            dates_list.append(date)
            humidity_max.append(None)
            days.append(date)

        humidity = weather.humidity
        if humidity_max[-1] is None or humidity > humidity_max[-1]:
            humidity_max[-1] = humidity

    return days, humidity_max


def plot_humidity_graph():
    days, humidity = get_humidity()
    days_num = dates.date2num(days)

    fig, ax = plt.subplots()
    bars = ax.bar(days_num, humidity, color='#42bff4')
    ax.set_xlabel('Day')
    ax.set_ylabel('Humidity (%)')
    ax.set_title('Humidity Forecast')
    ax.set_xticks(days_num)
    ax.xaxis.set_major_formatter(dates.DateFormatter('%m/%d'))

    ax.bar_label(bars, fmt=lambda x: f"{int(x)}%", label_type='edge', color='white')

    st.pyplot(fig)


if __name__ == '__main__':
    if st.button('Submit'):
        if location == '':
            st.warning('Provide a city name!!')
        else:
            try:
                weather_forcast()
                if graph == 'Bar Graph':
                    plot_bar_graph_temp()
                elif graph == 'Line Graph':
                    plot_line_graph_temp()
                upcoming_weather_alert()
                sunrise_sunset()
                plot_humidity_graph()
            except:
                error1 = NameError(
                    "Location Not Found!!\nTo make search more precise, put the city's name, comma, 2-letter country code. Like this one- (city, XY)"
                )
                st.exception(error1)
