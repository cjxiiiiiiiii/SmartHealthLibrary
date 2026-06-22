import requests
s = requests.Session()
r = s.get('http://localhost:8000/login/')
from bs4 import BeautifulSoup
csrf = BeautifulSoup(r.text,'lxml').select_one('input[name=csrfmiddlewaretoken]')['value']
s.post('http://localhost:8000/login/', data={'username':'elder_li','password':'pass123','csrfmiddlewaretoken':csrf})
r2 = s.get('http://localhost:8000/stats/')
text = r2.text
print('Size:', len(text))
print('Has dollar-func:', '$(function' in text)
print('Has echarts.init:', 'echarts.init' in text)
# Find the inline script content
import re
match = re.search(r'<script>\s*\n\s*\$\(function', text)
print('Has inline script with wrapper:', match is not None)
# Check for the closing });
print('Has closing });:', '});' in text[-500:])
# Print the first and last 200 chars of the inline script
scripts = re.findall(r'<script>(.*?)</script>', text, re.DOTALL)
if scripts:
    last = scripts[-1]
    print(f'Main script: {len(last)} chars')
    print(f'  Starts: {last[:80]}')
    print(f'  Ends: ...{last[-80:]}')
