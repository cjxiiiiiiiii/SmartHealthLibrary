import requests, re
s = requests.Session()
r = s.get('http://localhost:8000/login/')
from bs4 import BeautifulSoup
csrf = BeautifulSoup(r.text,'lxml').select_one('input[name=csrfmiddlewaretoken]')['value']
s.post('http://localhost:8000/login/', data={'username':'elder_li','password':'pass123','csrfmiddlewaretoken':csrf})
r2 = s.get('http://localhost:8000/stats/')
text = r2.text
print(f'Size: {len(text)}')
print(f'Has jquery: {"jquery" in text}')
print(f'Has echarts: {"echarts" in text}')
print(f'Has dollar-func: {"$(function" in text}')

scripts = re.findall(r'<script>(.*?)</script>', text, re.DOTALL)
for i, s in enumerate(scripts):
    if 'echarts' in s:
        ob = s.count('{')
        cb = s.count('}')
        op = s.count('(')
        cp = s.count(')')
        print(f'Script {i}: {len(s)} chars, {{={ob} }}={cb} (={op} )={cp}')
        if ob != cb:
            print('  BRACE MISMATCH - JS WILL FAIL!')
            # Find where the mismatch is
            depth = 0
            for j, ch in enumerate(s):
                if ch == '{': depth += 1
                elif ch == '}': depth -= 1
                if depth < 0:
                    print(f'  Extra }} at position {j}')
                    break
            if depth > 0:
                print(f'  Missing {depth} closing braces')
