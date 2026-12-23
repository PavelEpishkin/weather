from datetime import datetime, timedelta

class WeatherHistory:
    def __init__(self, city, weather_api_client):
        self.city = city
        self.api_client = weather_api_client
        self.end_date =  datetime.today()

    def get_last_7_days_temperatures(self):

        temperatures = {}
        
        for i in range(7):
            current_date = self.end_date - timedelta(days=i)
            date_str = current_date.strftime("%Y-%m-%d")
            
            try:
                temp = self.api_client.get_weather(self.city, date_str)
                temperatures[date_str] = temp
                
            except Exception as e:
                print(f"Ошибка при получении данных за {date_str}: {e}")
                temperatures[date_str] = None
                
        return temperatures

class WeatherAPIMock:
    def get_weather(self, city, date):
        return 15.5

mock_api = WeatherAPIMock()

my_history = WeatherHistory(
    city="Москва", 
    weather_api_client=mock_api
)

results = my_history.get_last_7_days_temperatures()

print("\nРезультаты:")
for date, temp in results.items():
    print(f"{date}: {temp}°C")