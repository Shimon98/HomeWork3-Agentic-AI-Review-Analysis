import ast
import operator

import requests


def get_weather(city: str) -> str:
    if city is None or city.strip() == "":
        return "Please provide a city name."

    city = city.strip()

    try:
        geocode_url = "https://geocoding-api.open-meteo.com/v1/search"
        geocode_params = {
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json",
        }

        geocode_response = requests.get(
            geocode_url,
            params=geocode_params,
            timeout=10,
        )
        geocode_response.raise_for_status()
        geocode_data = geocode_response.json()

        results = geocode_data.get("results", [])
        if len(results) == 0:
            return "Could not find weather information for " + city + "."

        location = results[0]
        latitude = location["latitude"]
        longitude = location["longitude"]
        location_name = location["name"]
        country = location.get("country", "")

        weather_url = "https://api.open-meteo.com/v1/forecast"
        weather_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,weather_code",
        }

        weather_response = requests.get(
            weather_url,
            params=weather_params,
            timeout=10,
        )
        weather_response.raise_for_status()
        weather_data = weather_response.json()

        current_weather = weather_data.get("current")
        if current_weather is None:
            return "Weather information is not available for " + city + "."

        temperature = current_weather["temperature_2m"]
        weather_code = current_weather["weather_code"]
        description = _weather_code_to_text(weather_code)

        display_name = location_name
        if country != "":
            display_name = display_name + ", " + country

        return (
            "The current temperature in "
            + display_name
            + " is "
            + str(temperature)
            + " degrees Celsius, "
            + description
            + "."
        )
    except requests.RequestException:
        return "Could not get weather information right now."
    except (KeyError, ValueError, TypeError):
        return "Received unexpected weather data."


def calculate_math(expression: str) -> str:
    if expression is None or expression.strip() == "":
        return "Please provide a math expression."

    expression = expression.strip()

    try:
        tree = ast.parse(expression, mode="eval")
        result = _calculate_ast_node(tree.body)
        result_text = _format_number(result)
        return "The result of " + expression + " is " + result_text + "."
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError):
        return "Could not calculate this expression safely."


def get_exchange_rate(from_currency: str, to_currency: str) -> str:
    if from_currency is None or to_currency is None:
        return "Please provide two currency codes."

    from_currency = from_currency.strip().upper()
    to_currency = to_currency.strip().upper()

    if not _is_currency_code(from_currency) or not _is_currency_code(to_currency):
        return "Currency codes must be 3-letter codes like USD or ILS."

    if from_currency == to_currency:
        return "Exchange rate: 1 " + from_currency + " is equal to 1 " + to_currency + "."

    try:
        url = "https://api.frankfurter.app/latest"
        params = {
            "from": from_currency,
            "to": to_currency,
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        rates = data.get("rates", {})
        if to_currency not in rates:
            return "Could not find an exchange rate for these currencies."

        rate = rates[to_currency]
        rate_text = _format_number(rate)
        return (
            "Exchange rate: 1 "
            + from_currency
            + " is equal to "
            + rate_text
            + " "
            + to_currency
            + "."
        )
    except requests.RequestException:
        return "Could not get exchange rate information right now."
    except (KeyError, ValueError, TypeError):
        return "Received unexpected exchange rate data."


def _calculate_ast_node(node):
    allowed_binary_operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
    }

    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numbers are allowed.")

    if isinstance(node, ast.BinOp):
        operator_type = type(node.op)
        if operator_type not in allowed_binary_operators:
            raise ValueError("Operator is not allowed.")

        left_value = _calculate_ast_node(node.left)
        right_value = _calculate_ast_node(node.right)

        if isinstance(node.op, ast.Pow) and abs(right_value) > 100:
            raise ValueError("Exponent is too large.")

        return allowed_binary_operators[operator_type](left_value, right_value)

    if isinstance(node, ast.UnaryOp):
        value = _calculate_ast_node(node.operand)

        if isinstance(node.op, ast.USub):
            return -value
        if isinstance(node.op, ast.UAdd):
            return value

        raise ValueError("Unary operator is not allowed.")

    raise ValueError("Expression is not allowed.")


def _format_number(value) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    return str(round(value, 6))


def _is_currency_code(value: str) -> bool:
    return len(value) == 3 and value.isalpha()


def _weather_code_to_text(weather_code: int) -> str:
    weather_descriptions = {
        0: "clear sky",
        1: "mainly clear",
        2: "partly cloudy",
        3: "cloudy",
        45: "foggy",
        48: "depositing rime fog",
        51: "light drizzle",
        53: "moderate drizzle",
        55: "dense drizzle",
        61: "slight rain",
        63: "moderate rain",
        65: "heavy rain",
        71: "slight snow",
        73: "moderate snow",
        75: "heavy snow",
        80: "slight rain showers",
        81: "moderate rain showers",
        82: "violent rain showers",
        95: "thunderstorm",
        96: "thunderstorm with slight hail",
        99: "thunderstorm with heavy hail",
    }

    return weather_descriptions.get(weather_code, "unknown weather conditions")
