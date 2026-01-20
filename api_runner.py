# api_runner.py
import json
import requests
import sys
from urllib.parse import urljoin
# what does this load_api_definition do? in english
# This function loads an API definition from a JSON file in the apizoo directory.
# The whole content of the file is definition? 
# Yes, the whole content of the file is loaded as a JSON object which defines the API's structure, including its base URL, endpoints, parameters, and other relevant information.
def load_api_definition(api_name):

    filepath = f"apizoo/{api_name}.json"
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ 找不到 API 定义文件: {filepath}")
        sys.exit(1)

# what does this find_endpoint do? in english
# This function searches through the API definition's endpoints list and 
# returns the endpoint object that matches the given name.
# what is endpoint object?
# An endpoint object is a dictionary that contains details about a specific API endpoint, 
# such as its name, path, HTTP method, and parameters.
def find_endpoint(api_def, endpoint_name):
    for ep in api_def.get("endpoints", []):
        if ep["name"] == endpoint_name:
            return ep
    raise ValueError(f"未找到 endpoint: {endpoint_name}")

# what does this build_url do? in english
# This function constructs the full URL for an API request by combining the base URL,
# the endpoint path, and any path parameters.
# what are path parameters?
# Path parameters are dynamic segments in the URL path that are replaced with actual values when making a request.
# why need path parameters?
# Path parameters are needed to specify particular resources or entities in the API, such as user IDs or item IDs.
# Path parameters are provided by api provider to identify specific resources in the API.
def build_url(base_url, path, path_params):
    url = base_url + path
    for key, value in path_params.items():
        # Replace placeholders in the path with actual values, how?
        # The function looks for placeholders in the format {key} within the URL path
        url = url.replace(f"{{{key}}}", str(value))
    return url

# **kwargs means what in python function definition?
# **kwargs allows a function to accept an arbitrary number of keyword arguments.
# so **kwargs is a fixed notation or just a convention?
# It is a fixed notation in Python used to capture additional keyword arguments as a dictionary.
def call_api(api_name, endpoint_name, **kwargs):
    
    api_def = load_api_definition(api_name)
    base_url = api_def["base_url"]
    endpoint = find_endpoint(api_def, endpoint_name)

    path_params = {}
    query_params = {}
    body_data = {}

    params_config = endpoint["parameters"]

    for key, value in kwargs.items():
        if key in params_config.get("path", []):
            path_params[key] = value
        elif key in params_config.get("query", []):
            query_params[key] = value
        elif key in params_config.get("body", []):
            body_data[key] = value
        else:
            print(f"⚠️ 警告：参数 '{key}' 在 API 定义中未声明，将被忽略")

    full_url = build_url(base_url, endpoint["path"], path_params)

    method = endpoint["method"].upper()
    headers = {"Content-Type": "application/json"}

    try:
        if method == "GET":
            response = requests.get(full_url, params=query_params, headers=headers)
        elif method == "POST":
            response = requests.post(full_url, json=body_data, params=query_params, headers=headers)
        else:
            raise NotImplementedError(f"暂不支持 {method} 方法")

        response.raise_for_status()  
        return response.json()

    except requests.exceptions.RequestException as e:
        print(f"❌ 请求失败: {e}")
        if hasattr(e.response, 'text'):
            print("响应内容:", e.response.text)
        return None

if __name__ == "__main__":

    print("🔍 调用 get_user (user_id=1)...")
    result = call_api("JSONPlaceholder", "get_user", user_id=1)
    if result:
        print("✅ 用户名:", result.get("name"))
        print("📧 邮箱:", result.get("email"))

    print("\n" + "="*50 + "\n")


    print("📝 调用 create_post...")
    result = call_api(
        "JSONPlaceholder",
        "create_post",
        title="Hello from API Runner",
        body="This is a test post.",
        userId=1
    )
    if result:
        print("✅ 创建成功! ID:", result.get("id"))