"""生成项目完整代码文档到桌面"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

doc = Document()
for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

style = doc.styles['Normal']
style.font.name = 'Courier New'
style.font.size = Pt(8.5)
style.paragraph_format.line_spacing = 1.15
style.paragraph_format.space_after = Pt(1)
style.paragraph_format.first_line_indent = Pt(0)

def title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True; run.font.size = Pt(18); run.font.name = '黑体'

def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run('=' * 70)
    run.font.size = Pt(7); run.font.color.rgb = RGBColor(180,180,180)
    p = doc.add_paragraph()
    run = p.add_run('  ' + text)
    run.bold = True; run.font.size = Pt(13); run.font.name = '黑体'

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    run = p.add_run('  ' + text)
    run.bold = True; run.font.size = Pt(11); run.font.name = '宋体'
    run.font.color.rgb = RGBColor(46,125,50)

def desc(text):
    p = doc.add_paragraph()
    run = p.add_run('    ' + text)
    run.font.size = Pt(8.5); run.font.name = '楷体'
    run.font.color.rgb = RGBColor(100,100,100)

def code_block(filepath, content, limit=80):
    h2(filepath)
    lines = content.split('\n')
    if len(lines) > limit:
        snippet = '\n'.join(lines[:limit])
        snippet += f'\n    ... (共{len(lines)}行，此处省略{len(lines)-limit}行)'
    else:
        snippet = content
    p = doc.add_paragraph()
    run = p.add_run(snippet)
    run.font.size = Pt(7.5); run.font.name = 'Courier New'

def read_file(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception:
        return '[文件读取失败]'

BASE = 'C:/Users/lenovo/health_lib'

# ==================== 封面 ====================
title('智慧健康阅读疗愈图书管理系统')
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('完整项目代码文档 v1.0'); run.font.size = Pt(12); run.font.name = '楷体'
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Python3.9 + Django4.2 + MySQL8.0 + Bootstrap5 + ECharts5'); run.font.size = Pt(10)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('六大应用模块 · 十一张数据表 · 完整前后端代码'); run.font.size = Pt(10)

# ==================== 目录 ====================
h1('项目结构概览')
desc('项目根目录: health_lib/')
desc('├── config/         全局配置（settings.py, urls.py, wsgi.py）')
desc('├── apps/           六大业务应用')
desc('│   ├── user/       用户管理（自定义User + 老年分层）')
desc('│   ├── book/       图书管理（馆藏 + 疗愈书单）')
desc('│   ├── borrow/     借阅管理（事务锁 + 罚金）')
desc('│   ├── health/     健康资讯（爬虫 + jieba分词）')
desc('│   ├── logrecord/  行为日志（埋点 + ECharts + 导出）')
desc('│   └── reading_therapy/  阅读疗法（活动 + 评测 + 推荐）')
desc('├── templates/      常规模板（6个HTML页面）')
desc('├── templatesold/   老年适老化模板')
desc('├── static/         静态资源')
desc('├── media/          用户上传/爬虫图片')
desc('├── logs/           行为日志文件')
desc('├── manage.py       项目管理入口')
desc('└── requirements.txt  依赖清单')

# ==================== 模块1：全局配置 ====================
h1('模块一：全局配置 — config/')
desc('项目入口配置，包含数据库、中间件、模板、常量定义')

code_block('config/settings.py', read_file(f'{BASE}/config/settings.py'), limit=100)
code_block('config/urls.py', read_file(f'{BASE}/config/urls.py'))
code_block('config/wsgi.py', read_file(f'{BASE}/config/wsgi.py'))
code_block('manage.py', read_file(f'{BASE}/manage.py'))
code_block('requirements.txt', read_file(f'{BASE}/requirements.txt'))

# ==================== 模块2：用户管理 ====================
h1('模块二：用户管理 — apps/user/')
desc('自定义User模型，60岁自动标记老年分层（低龄/高龄/超高龄），获得感四维指数')

code_block('apps/user/models.py', read_file(f'{BASE}/apps/user/models.py'), limit=120)
code_block('apps/user/views.py', read_file(f'{BASE}/apps/user/views.py'), limit=80)
code_block('apps/user/urls.py', read_file(f'{BASE}/apps/user/urls.py'))
code_block('apps/user/middleware.py', read_file(f'{BASE}/apps/user/middleware.py'))
code_block('apps/user/context_processors.py', read_file(f'{BASE}/apps/user/context_processors.py'))

# ==================== 模块3：图书管理 ====================
h1('模块三：图书管理 — apps/book/')
desc('馆藏图书 + 疗愈书单双轨管理，支持jieba疗愈标签')

code_block('apps/book/models.py', read_file(f'{BASE}/apps/book/models.py'), limit=100)
code_block('apps/book/views.py', read_file(f'{BASE}/apps/book/views.py'), limit=80)
code_block('apps/book/urls.py', read_file(f'{BASE}/apps/book/urls.py'))
code_block('apps/book/crawler.py', read_file(f'{BASE}/apps/book/crawler.py'), limit=60)
code_block('apps/book/admin.py', read_file(f'{BASE}/apps/book/admin.py'), limit=60)

# ==================== 模块4：借阅管理 ====================
h1('模块四：借阅管理 — apps/borrow/')
desc('事务锁防并发超借 + 逾期罚金自动计算 + 老年优待借期')

code_block('apps/borrow/models.py', read_file(f'{BASE}/apps/borrow/models.py'), limit=100)
code_block('apps/borrow/views.py', read_file(f'{BASE}/apps/borrow/views.py'), limit=80)
code_block('apps/borrow/urls.py', read_file(f'{BASE}/apps/borrow/urls.py'))

# ==================== 模块5：健康资讯 ====================
h1('模块五：健康资讯 — apps/health/')
desc('爬虫抓取权威源 + jieba疗愈维度分词 + 营销谣言过滤')

code_block('apps/health/models.py', read_file(f'{BASE}/apps/health/models.py'), limit=80)
code_block('apps/health/views.py', read_file(f'{BASE}/apps/health/views.py'), limit=80)
code_block('apps/health/urls.py', read_file(f'{BASE}/apps/health/urls.py'))
code_block('apps/health/crawler.py', read_file(f'{BASE}/apps/health/crawler.py'), limit=80)
code_block('apps/health/reading_therapy_crawler.py', read_file(f'{BASE}/apps/health/reading_therapy_crawler.py'), limit=50)

# ==================== 模块6：行为日志 ====================
h1('模块六：行为日志 — apps/logrecord/')
desc('全场景行为埋点 + ECharts可视化 + CSV/xlwt数据导出')

code_block('apps/logrecord/models.py', read_file(f'{BASE}/apps/logrecord/models.py'), limit=100)
code_block('apps/logrecord/views.py', read_file(f'{BASE}/apps/logrecord/views.py'), limit=100)
code_block('apps/logrecord/urls.py', read_file(f'{BASE}/apps/logrecord/urls.py'))
code_block('apps/logrecord/middleware.py', read_file(f'{BASE}/apps/logrecord/middleware.py'), limit=80)

# ==================== 模块7：阅读疗法（核心） ====================
h1('模块七：阅读疗法 — apps/reading_therapy/ (核心创新模块)')
desc('三段式路径：资源筹备→活动开展→效果反馈闭环，4张专属表')

code_block('apps/reading_therapy/models.py', read_file(f'{BASE}/apps/reading_therapy/models.py'), limit=120)
code_block('apps/reading_therapy/views.py', read_file(f'{BASE}/apps/reading_therapy/views.py'), limit=100)
code_block('apps/reading_therapy/urls.py', read_file(f'{BASE}/apps/reading_therapy/urls.py'))
code_block('apps/reading_therapy/context_processors.py', read_file(f'{BASE}/apps/reading_therapy/context_processors.py'))

# ==================== 模块8：核心工具 ====================
h1('模块八：核心工具 — apps/core/')
desc('jieba疗愈维度标签引擎，焦虑舒缓/睡眠改善/怀旧疗愈等8维标签')

code_block('apps/core/therapy.py', read_file(f'{BASE}/apps/core/therapy.py'), limit=80)

# ==================== 模块9：前端页面 ====================
h1('模块九：前端页面 — templates/')
desc('Bootstrap5 + jQuery + ECharts5，老年友好设计')

code_block('templates/login.html', read_file(f'{BASE}/templates/login.html'), limit=50)
code_block('templates/home.html', read_file(f'{BASE}/templates/home.html'), limit=80)
code_block('templates/books.html', read_file(f'{BASE}/templates/books.html'), limit=50)
code_block('templates/health.html', read_file(f'{BASE}/templates/health.html'), limit=50)
code_block('templates/therapy.html', read_file(f'{BASE}/templates/therapy.html'), limit=50)
code_block('templates/stats.html', read_file(f'{BASE}/templates/stats.html'), limit=50)
code_block('templatesold/home.html (老年版首页)', read_file(f'{BASE}/templatesold/home.html'), limit=40)

# ==================== 附录 ====================
h1('附录：关键数据表ER关系')
desc('sys_user (1) ──< borrow_record (N) ──> book (1)')
desc('sys_user (1) ──< browse_log (N)')
desc('sys_user (1) ──< user_activity_join (N) ──> therapy_activity (1)')
desc('sys_user (1) ──< therapy_evaluation (N)')
desc('book (1) ──< therapy_book (1:1)')
desc('therapy_activity (1) ──< therapy_book (M:N)')

h1('附录：部署启动命令')
desc('1. pip install -r requirements.txt')
desc('2. 修改 config/settings.py 中数据库配置')
desc('3. python manage.py makemigrations')
desc('4. python manage.py migrate')
desc('5. python manage.py createsuperuser')
desc('6. python manage.py runserver 0.0.0.0:8000')
desc('7. 浏览器访问 http://localhost:8000/login/')
desc('')
desc('【管理命令】')
desc('python manage.py crawl_health   # 健康资讯爬虫')
desc('python manage.py crawl_therapy  # 阅读疗法文献爬虫')
desc('python manage.py crawl_books    # 图书爬虫')
desc('python manage.py auto_crawl     # 定时自动爬虫')

# 保存
desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
filename = os.path.join(desktop, '智慧健康图书系统——完整项目代码.docx')
doc.save(filename)
print(f'已保存到: {filename}')
print(f'文件大小: {os.path.getsize(filename)} bytes')
