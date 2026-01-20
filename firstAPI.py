import requests
url = "https://jsonplaceholder.typicode.com/users/1"

response = requests.get(url)

if response.status_code == 200:
    data = response.json()
    print("username:", data["name"])
    print("email:", data["email"])
else:
    print("Error:", response.status_code)