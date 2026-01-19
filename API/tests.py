import requests

url = "http://10.17.19.44:8013/api/convert/"

# Replace with actual base64 string
base64_data = "BASE64_ENCODED_MP3_STRING_HERE"

response = requests.post(url, data={"base64_data": base64_data})

