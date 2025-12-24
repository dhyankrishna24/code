import tkinter as tk
from tkinter import ttk, messagebox
import urllib.request
import urllib.parse
import json
from datetime import datetime

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather App")
        self.root.geometry("1000x800")
        self.root.configure(bg="#1a1a2e")
        
        # Configure styles
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_styles()
        
        # Create main container
        self.main_frame = ttk.Frame(root, style="Main.TFrame")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create UI sections
        self.create_header()
        self.create_current_weather_section()
        self.create_hourly_section()
        self.create_daily_section()
        
        # Load current location automatically
        self.get_current_location()
    
    def configure_styles(self):
        # Main frame style
        self.style.configure("Main.TFrame", background="#1a1a2e")
        self.style.configure("Card.TFrame", background="#16213e")
        self.style.configure("TLabel", background="#16213e", foreground="white", font=("Segoe UI", 10))
        self.style.configure("Title.TLabel", background="#1a1a2e", foreground="white", font=("Segoe UI", 24, "bold"))
        self.style.configure("Subtitle.TLabel", background="#16213e", foreground="#00d9ff", font=("Segoe UI", 14, "bold"))
        self.style.configure("Value.TLabel", background="#16213e", foreground="#ffffff", font=("Segoe UI", 12))
        self.style.configure("BigTemp.TLabel", background="#16213e", foreground="#00d9ff", font=("Segoe UI", 48, "bold"))
        self.style.configure("TButton", font=("Segoe UI", 10))
        self.style.configure("TEntry", font=("Segoe UI", 10))
    
    def create_header(self):
        header_frame = ttk.Frame(self.main_frame, style="Main.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header_frame, text="🌤 Weather App", style="Title.TLabel").pack(side=tk.LEFT)
        
        # Location label
        self.location_label = ttk.Label(header_frame, text="", style="TLabel", background="#1a1a2e", font=("Segoe UI", 12))
        self.location_label.pack(side=tk.LEFT, padx=(20, 0))
        
        # Search frame
        search_frame = ttk.Frame(header_frame, style="Main.TFrame")
        search_frame.pack(side=tk.RIGHT)
        
        ttk.Label(search_frame, text="City:", style="TLabel", background="#1a1a2e").pack(side=tk.LEFT, padx=(0, 5))
        self.city_entry = ttk.Entry(search_frame, width=20)
        self.city_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.city_entry.insert(0, "Berlin")
        self.city_entry.bind("<Return>", lambda e: self.on_city_search())
        
        search_btn = ttk.Button(search_frame, text="Search", command=self.on_city_search)
        search_btn.pack(side=tk.LEFT)
        
        # Current location button
        loc_btn = ttk.Button(search_frame, text="📍 My Location", command=self.get_current_location)
        loc_btn.pack(side=tk.LEFT, padx=(10, 0))
    
    def create_current_weather_section(self):
        self.current_frame = ttk.Frame(self.main_frame, style="Card.TFrame")
        self.current_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Left side - main temperature
        left_frame = ttk.Frame(self.current_frame, style="Card.TFrame")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        ttk.Label(left_frame, text="Current Weather", style="Subtitle.TLabel").pack(anchor=tk.W)
        
        self.temp_label = ttk.Label(left_frame, text="--°C", style="BigTemp.TLabel")
        self.temp_label.pack(anchor=tk.W, pady=(10, 0))
        
        self.feels_like_label = ttk.Label(left_frame, text="Feels like: --°C", style="Value.TLabel")
        self.feels_like_label.pack(anchor=tk.W)
        
        self.weather_desc_label = ttk.Label(left_frame, text="", style="Value.TLabel")
        self.weather_desc_label.pack(anchor=tk.W)
        
        # Right side - details
        right_frame = ttk.Frame(self.current_frame, style="Card.TFrame")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=20, pady=20)
        
        # Left details column
        details_left = [
            ("humidity", "💧 Humidity:", "--"),
            ("wind", "💨 Wind:", "--"),
            ("wind_gusts", "🌬 Wind Gusts:", "--"),
            ("pressure", "🔽 Pressure:", "--"),
            ("surface_pressure", "📊 Surface:", "--"),
        ]
        
        # Right details column
        details_right = [
            ("cloud", "☁ Cloud Cover:", "--"),
            ("precip", "🌧 Precipitation:", "--"),
            ("rain", "💦 Rain:", "--"),
            ("snow", "❄ Snowfall:", "--"),
            ("showers", "🚿 Showers:", "--"),
        ]
        
        self.detail_labels = {}
        
        # Left column
        left_details = ttk.Frame(right_frame, style="Card.TFrame")
        left_details.pack(side=tk.LEFT, padx=(0, 20))
        for key, label_text, default in details_left:
            frame = ttk.Frame(left_details, style="Card.TFrame")
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=label_text, style="TLabel", width=15).pack(side=tk.LEFT)
            self.detail_labels[key] = ttk.Label(frame, text=default, style="Value.TLabel")
            self.detail_labels[key].pack(side=tk.LEFT)
        
        # Right column
        right_details = ttk.Frame(right_frame, style="Card.TFrame")
        right_details.pack(side=tk.LEFT)
        for key, label_text, default in details_right:
            frame = ttk.Frame(right_details, style="Card.TFrame")
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=label_text, style="TLabel", width=15).pack(side=tk.LEFT)
            self.detail_labels[key] = ttk.Label(frame, text=default, style="Value.TLabel")
            self.detail_labels[key].pack(side=tk.LEFT)
    
    def create_hourly_section(self):
        section_frame = ttk.Frame(self.main_frame, style="Card.TFrame")
        section_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(section_frame, text="Hourly Forecast (Next 24 Hours)", style="Subtitle.TLabel").pack(anchor=tk.W, padx=20, pady=(10, 5))
        
        # Scrollable hourly container
        canvas_frame = ttk.Frame(section_frame, style="Card.TFrame")
        canvas_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        self.hourly_canvas = tk.Canvas(canvas_frame, height=160, bg="#16213e", highlightthickness=0)
        self.hourly_scrollbar = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=self.hourly_canvas.xview)
        
        self.hourly_inner_frame = ttk.Frame(self.hourly_canvas, style="Card.TFrame")
        
        self.hourly_canvas.create_window((0, 0), window=self.hourly_inner_frame, anchor=tk.NW)
        self.hourly_canvas.configure(xscrollcommand=self.hourly_scrollbar.set)
        
        self.hourly_canvas.pack(fill=tk.X)
        self.hourly_scrollbar.pack(fill=tk.X)
        
        self.hourly_inner_frame.bind("<Configure>", lambda e: self.hourly_canvas.configure(scrollregion=self.hourly_canvas.bbox("all")))
    
    def create_daily_section(self):
        section_frame = ttk.Frame(self.main_frame, style="Card.TFrame")
        section_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        ttk.Label(section_frame, text="7-Day Forecast", style="Subtitle.TLabel").pack(anchor=tk.W, padx=20, pady=(10, 5))
        
        # Daily container
        self.daily_frame = ttk.Frame(section_frame, style="Card.TFrame")
        self.daily_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
    
    def on_city_search(self):
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showerror("Error", "Please enter a city name")
            return
        
        # Use Open-Meteo Geocoding API
        geocode_url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(city)}&count=1&language=en&format=json"
        
        try:
            with urllib.request.urlopen(geocode_url, timeout=10) as response:
                data = json.loads(response.read().decode())
                results = data.get("results", [])
                
                if not results:
                    messagebox.showerror("Error", f"City '{city}' not found")
                    return
                
                location = results[0]
                lat = location.get("latitude")
                lon = location.get("longitude")
                name = location.get("name", city)
                country = location.get("country", "")
                admin = location.get("admin1", "")
                
                # Update location display
                location_str = name
                if admin:
                    location_str += f", {admin}"
                if country:
                    location_str += f", {country}"
                self.location_label.config(text=f"📍 {location_str}")
                
                self.fetch_weather(lat, lon)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to find location: {str(e)}")
    
    def get_current_location(self):
        """Get current location using IP geolocation"""
        try:
            # Use ip-api.com for free IP geolocation
            with urllib.request.urlopen("http://ip-api.com/json/", timeout=10) as response:
                data = json.loads(response.read().decode())
                
                if data.get("status") == "success":
                    lat = data.get("lat")
                    lon = data.get("lon")
                    city = data.get("city", "")
                    region = data.get("regionName", "")
                    country = data.get("country", "")
                    
                    # Update location display
                    location_str = city
                    if region:
                        location_str += f", {region}"
                    if country:
                        location_str += f", {country}"
                    self.location_label.config(text=f"📍 {location_str}")
                    
                    # Update city entry
                    self.city_entry.delete(0, tk.END)
                    self.city_entry.insert(0, city)
                    
                    self.fetch_weather(lat, lon)
                else:
                    # Fallback to Berlin if geolocation fails
                    self.location_label.config(text="📍 Berlin, Germany")
                    self.fetch_weather(52.52, 13.41)
        except Exception as e:
            # Fallback to Berlin if geolocation fails
            self.location_label.config(text="📍 Berlin, Germany (default)")
            self.fetch_weather(52.52, 13.41)
    
    def fetch_weather(self, lat, lon):
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}"
            f"&daily=temperature_2m_max,temperature_2m_min,wind_speed_10m_max,wind_gusts_10m_max,precipitation_sum,precipitation_hours,precipitation_probability_max,weather_code,sunrise,sunset,uv_index_max,rain_sum,snowfall_sum"
            f"&hourly=temperature_2m,relative_humidity_2m,dew_point_2m,apparent_temperature,precipitation,precipitation_probability,rain,wind_speed_10m,wind_direction_10m,weather_code,visibility,uv_index,snowfall"
            f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,wind_speed_10m,wind_direction_10m,wind_gusts_10m,precipitation,rain,showers,snowfall,weather_code,cloud_cover,pressure_msl,surface_pressure"
            f"&timezone=auto"
        )
        
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                data = json.loads(response.read().decode())
                self.update_ui(data)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch weather data: {str(e)}")
    
    def get_weather_description(self, code):
        weather_codes = {
            0: ("☀️", "Clear sky"),
            1: ("🌤", "Mainly clear"),
            2: ("⛅", "Partly cloudy"),
            3: ("☁️", "Overcast"),
            45: ("🌫", "Fog"),
            48: ("🌫", "Depositing rime fog"),
            51: ("🌧", "Light drizzle"),
            53: ("🌧", "Moderate drizzle"),
            55: ("🌧", "Dense drizzle"),
            61: ("🌧", "Slight rain"),
            63: ("🌧", "Moderate rain"),
            65: ("🌧", "Heavy rain"),
            71: ("🌨", "Slight snow"),
            73: ("🌨", "Moderate snow"),
            75: ("🌨", "Heavy snow"),
            77: ("🌨", "Snow grains"),
            80: ("🌦", "Slight rain showers"),
            81: ("🌦", "Moderate rain showers"),
            82: ("🌦", "Violent rain showers"),
            85: ("🌨", "Slight snow showers"),
            86: ("🌨", "Heavy snow showers"),
            95: ("⛈", "Thunderstorm"),
            96: ("⛈", "Thunderstorm with slight hail"),
            99: ("⛈", "Thunderstorm with heavy hail"),
        }
        return weather_codes.get(code, ("❓", "Unknown"))
    
    def get_wind_direction(self, degrees):
        directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
        idx = round(degrees / 22.5) % 16
        return directions[idx]
    
    def get_uv_level(self, uv):
        """Get UV index danger level"""
        try:
            uv = float(uv)
            if uv <= 2:
                return "Low"
            elif uv <= 5:
                return "Moderate"
            elif uv <= 7:
                return "High"
            elif uv <= 10:
                return "Very High"
            else:
                return "Extreme"
        except:
            return "--"
    
    def update_ui(self, data):
        current = data.get("current", {})
        hourly = data.get("hourly", {})
        daily = data.get("daily", {})
        
        # Update current weather
        temp = current.get("temperature_2m", "--")
        feels_like = current.get("apparent_temperature", "--")
        weather_code = current.get("weather_code", 0)
        emoji, desc = self.get_weather_description(weather_code)
        
        self.temp_label.config(text=f"{temp}°C")
        self.feels_like_label.config(text=f"Feels like: {feels_like}°C")
        self.weather_desc_label.config(text=f"{emoji} {desc}")
        
        # Update details
        humidity = current.get("relative_humidity_2m", "--")
        wind_speed = current.get("wind_speed_10m", "--")
        wind_dir = current.get("wind_direction_10m", 0)
        wind_gusts = current.get("wind_gusts_10m", "--")
        pressure = current.get("pressure_msl", "--")
        surface_pressure = current.get("surface_pressure", "--")
        cloud = current.get("cloud_cover", "--")
        precip = current.get("precipitation", "--")
        rain = current.get("rain", "--")
        snow = current.get("snowfall", "--")
        showers = current.get("showers", "--")
        
        self.detail_labels["humidity"].config(text=f"{humidity}%")
        self.detail_labels["wind"].config(text=f"{wind_speed} km/h {self.get_wind_direction(wind_dir)}")
        self.detail_labels["wind_gusts"].config(text=f"{wind_gusts} km/h")
        self.detail_labels["pressure"].config(text=f"{pressure} hPa")
        self.detail_labels["surface_pressure"].config(text=f"{surface_pressure} hPa")
        self.detail_labels["cloud"].config(text=f"{cloud}%")
        self.detail_labels["precip"].config(text=f"{precip} mm")
        self.detail_labels["rain"].config(text=f"{rain} mm")
        self.detail_labels["snow"].config(text=f"{snow} cm")
        self.detail_labels["showers"].config(text=f"{showers} mm")
        
        # Update hourly forecast
        self.update_hourly(hourly)
        
        # Update daily forecast
        self.update_daily(daily)
    
    def update_hourly(self, hourly):
        # Clear existing widgets
        for widget in self.hourly_inner_frame.winfo_children():
            widget.destroy()
        
        times = hourly.get("time", [])
        temps = hourly.get("temperature_2m", [])
        humidity = hourly.get("relative_humidity_2m", [])
        weather_codes = hourly.get("weather_code", [])
        precip_prob = hourly.get("precipitation_probability", [])
        wind_speed = hourly.get("wind_speed_10m", [])
        uv_index = hourly.get("uv_index", [])
        visibility = hourly.get("visibility", [])
        
        # Find current hour index
        now = datetime.now()
        current_hour_idx = 0
        for i, t in enumerate(times):
            hour_time = datetime.fromisoformat(t)
            if hour_time >= now:
                current_hour_idx = i
                break
        
        # Show next 24 hours
        for i in range(current_hour_idx, min(current_hour_idx + 24, len(times))):
            hour_frame = ttk.Frame(self.hourly_inner_frame, style="Card.TFrame")
            hour_frame.pack(side=tk.LEFT, padx=5, pady=5)
            
            hour_time = datetime.fromisoformat(times[i])
            hour_str = hour_time.strftime("%H:%M")
            
            emoji, _ = self.get_weather_description(weather_codes[i] if i < len(weather_codes) else 0)
            
            ttk.Label(hour_frame, text=hour_str, style="TLabel").pack()
            ttk.Label(hour_frame, text=emoji, style="Value.TLabel", font=("Segoe UI", 20)).pack()
            ttk.Label(hour_frame, text=f"{temps[i]}°C", style="Value.TLabel").pack()
            ttk.Label(hour_frame, text=f"💧{humidity[i]}%", style="TLabel").pack()
            
            # Precipitation probability
            prob = precip_prob[i] if i < len(precip_prob) else 0
            ttk.Label(hour_frame, text=f"🌧{prob}%", style="TLabel").pack()
            
            # Wind speed
            wind = wind_speed[i] if i < len(wind_speed) else "--"
            ttk.Label(hour_frame, text=f"💨{wind}", style="TLabel").pack()
    
    def update_daily(self, daily):
        # Clear existing widgets
        for widget in self.daily_frame.winfo_children():
            widget.destroy()
        
        dates = daily.get("time", [])
        max_temps = daily.get("temperature_2m_max", [])
        min_temps = daily.get("temperature_2m_min", [])
        precip = daily.get("precipitation_sum", [])
        precip_prob = daily.get("precipitation_probability_max", [])
        wind_max = daily.get("wind_speed_10m_max", [])
        weather_codes = daily.get("weather_code", [])
        sunrise = daily.get("sunrise", [])
        sunset = daily.get("sunset", [])
        uv_max = daily.get("uv_index_max", [])
        rain_sum = daily.get("rain_sum", [])
        snow_sum = daily.get("snowfall_sum", [])
        
        for i in range(len(dates)):
            day_frame = ttk.Frame(self.daily_frame, style="Card.TFrame")
            day_frame.pack(fill=tk.X, pady=2)
            
            date = datetime.fromisoformat(dates[i])
            day_name = date.strftime("%A") if i > 0 else "Today"
            date_str = date.strftime("%b %d")
            
            emoji, desc = self.get_weather_description(weather_codes[i] if i < len(weather_codes) else 0)
            
            # Day name
            ttk.Label(day_frame, text=f"{day_name}", style="Value.TLabel", width=10).pack(side=tk.LEFT, padx=(0, 5))
            ttk.Label(day_frame, text=date_str, style="TLabel", width=6).pack(side=tk.LEFT, padx=(0, 5))
            
            # Weather icon
            ttk.Label(day_frame, text=f"{emoji}", style="TLabel", width=3).pack(side=tk.LEFT, padx=(0, 5))
            
            # Temperatures
            max_t = max_temps[i] if i < len(max_temps) else "--"
            min_t = min_temps[i] if i < len(min_temps) else "--"
            ttk.Label(day_frame, text=f"🔺{max_t}°", style="Value.TLabel", width=7).pack(side=tk.LEFT)
            ttk.Label(day_frame, text=f"🔻{min_t}°", style="TLabel", width=7).pack(side=tk.LEFT)
            
            # Precipitation probability
            prob = precip_prob[i] if i < len(precip_prob) else 0
            ttk.Label(day_frame, text=f"💧{prob}%", style="TLabel", width=6).pack(side=tk.LEFT)
            
            # Rain/Snow
            r = rain_sum[i] if i < len(rain_sum) else 0
            s = snow_sum[i] if i < len(snow_sum) else 0
            ttk.Label(day_frame, text=f"🌧{r}mm", style="TLabel", width=8).pack(side=tk.LEFT)
            ttk.Label(day_frame, text=f"❄{s}cm", style="TLabel", width=7).pack(side=tk.LEFT)
            
            # UV Index
            uv = uv_max[i] if i < len(uv_max) else "--"
            uv_color = self.get_uv_level(uv)
            ttk.Label(day_frame, text=f"☀UV:{uv}", style="TLabel", width=7).pack(side=tk.LEFT)
            
            # Wind
            w = wind_max[i] if i < len(wind_max) else "--"
            ttk.Label(day_frame, text=f"💨{w}", style="TLabel", width=6).pack(side=tk.LEFT)
            
            # Sunrise/Sunset
            sr = datetime.fromisoformat(sunrise[i]).strftime("%H:%M") if i < len(sunrise) else "--"
            ss = datetime.fromisoformat(sunset[i]).strftime("%H:%M") if i < len(sunset) else "--"
            ttk.Label(day_frame, text=f"🌅{sr}", style="TLabel", width=7).pack(side=tk.LEFT)
            ttk.Label(day_frame, text=f"🌇{ss}", style="TLabel", width=7).pack(side=tk.LEFT)


def main():
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
