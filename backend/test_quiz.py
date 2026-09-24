import requests

url = "http://127.0.0.1:5000/quiz/3/submit"

data = {
    "answers": {
        "1": 1,
        "2": 1,
        "3": 0,
        "4": 0,
        "5": 2
    }
}

response = requests.post(url, json=data)

print(response.status_code)
print(response.json())