import http.client
import json

conn = http.client.HTTPSConnection("google.serper.dev")
payload = json.dumps({
  "q": "apple inc",
  "location": "Sao Paulo, State of Sao Paulo, Brazil",
  "gl": "br",
  "hl": "pt-br",
  "page": 3
})
headers = {
  'X-API-KEY': '631e3d34e0ca5c3540d629c8095ce702a9937901',
  'Content-Type': 'application/json'
}
conn.request("POST", "/search", payload, headers)
res = conn.getresponse()
data = res.read()
print(data.decode("utf-8"))