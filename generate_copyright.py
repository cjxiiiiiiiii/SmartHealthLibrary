"""生成软著申请材料：源代码文档 + 用户手册"""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

# ========== 1. 源代码文档 ==========
doc1 = Document()
for s in doc1.sections:
    s.top_margin = Cm(2); s.bottom_margin = Cm(2)
    s.left_margin = Cm(2.5); s.right_margin = Cm(2.5)

style = doc1.styles['Normal']
style.font.name = 'Courier New'; style.font.size = Pt(8)
style.paragraph_format.line_spacing = 1.1
style.paragraph_format.first_line_indent = Pt(0)

def add_header(doc, text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text); run.bold = True; run.font.size = Pt(12); run.font.name = '宋体'

def add_code(doc, filepath, label):
    p = doc.add_paragraph()
    run = p.add_run(f'// ========== {label} =========='); run.bold = True; run.font.size = Pt(9)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()[:80]
        for line in lines:
            p = doc.add_paragraph(line.rstrip())
            p.paragraph_format.space_after = Pt(0)
    except:
        p = doc.add_paragraph('[文件未找到]')
    doc.add_paragraph('')

add_header(doc1, '智慧健康阅读疗愈图书管理系统——源程序文档')
add_header(doc1, '（软件著作权申请材料）')

files = [
    ('C:/Users/lenovo/health_lib/config/settings.py', '全局配置文件'),
    ('C:/Users/lenovo/health_lib/config/urls.py', '主路由配置'),
    ('C:/Users/lenovo/health_lib/apps/user/models.py', '用户模型（老年分层）'),
    ('C:/Users/lenovo/health_lib/apps/borrow/models.py', '借阅模型（事务锁）'),
    ('C:/Users/lenovo/health_lib/apps/book/models.py', '图书+疗愈书单模型'),
    ('C:/Users/lenovo/health_lib/apps/health/models.py', '健康资讯模型'),
    ('C:/Users/lenovo/health_lib/apps/logrecord/models.py', '行为日志模型'),
    ('C:/Users/lenovo/health_lib/apps/reading_therapy/models.py', '阅读疗法模型（核心）'),
    ('C:/Users/lenovo/health_lib/apps/core/therapy.py', 'jieba疗愈标签引擎'),
    ('C:/Users/lenovo/health_lib/apps/user/views.py', '用户视图'),
    ('C:/Users/lenovo/health_lib/apps/borrow/views.py', '借阅视图'),
    ('C:/Users/lenovo/health_lib/apps/reading_therapy/views.py', '阅读疗法视图'),
    ('C:/Users/lenovo/health_lib/apps/logrecord/views.py', '统计+导出视图'),
]

for path, label in files:
    add_code(doc1, path, label)

desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
doc1.save(os.path.join(desktop, '软著申请——源程序文档.docx'))
print('源代码文档已保存')

# ========== 2. 用户手册 ==========
doc2 = Document()
for s in doc2.sections:
    s.top_margin = Cm(2.5); s.bottom_margin = Cm(2.5)
    s.left_margin = Cm(2.8); s.right_margin = Cm(2.8)
st2 = doc2.styles['Normal']
st2.font.name = '宋体'; st2.font.size = Pt(12)
st2.paragraph_format.line_spacing = 1.6
st2.paragraph_format.first_line_indent = Pt(24)

def h1(text):
    p = doc2.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0); p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text); run.bold = True; run.font.size = Pt(18); run.font.name = '黑体'

def h2(text):
    p = doc2.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0); p.paragraph_format.space_before = Pt(12)
    run = p.add_run(text); run.bold = True; run.font.size = Pt(14); run.font.name = '黑体'

def body(text):
    doc2.add_paragraph(text)

h1('智慧健康阅读疗愈图书管理系统\n用户操作手册')
p = doc2.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
run = p.add_run('版本：V1.0    日期：2026年6月'); run.font.size = Pt(10)

h2('一、系统概述')
body('智慧健康阅读疗愈图书管理系统是一套基于Django框架开发的B/S架构Web应用，旨在为公共图书馆提供集图书借阅、健康资讯推送、阅读疗愈活动管理于一体的数字化平台。系统采用双模板机制，支持常规浏览与老年适老化两种界面模式，配备jieba中文分词疗愈标签、ECharts数据可视化、Excel数据导出等辅助功能。')

h2('二、运行环境')
body('操作系统：Windows 10/11 或 Linux（推荐Ubuntu 20.04+）；Python版本：3.9及以上；数据库：SQLite（开发）/ MySQL 8.0（生产）；浏览器：Chrome 80+ / Edge 80+ / Firefox 75+。')

h2('三、安装与启动')
body('第一步：解压项目文件到任意目录。第二步：打开命令行，进入项目根目录，执行"pip install -r requirements.txt"安装依赖包。第三步：执行"python manage.py migrate"初始化数据库。第四步：执行"python manage.py init_demo"一键生成演示数据。第五步：执行"python manage.py runserver"启动服务器。第六步：打开浏览器访问 http://localhost:8000/ 进入登录页面。')

h2('四、功能操作说明')
h2('4.1 用户登录')
body('在登录页面输入用户名和密码，点击"登录"按钮进入系统。系统预置测试账号：管理员（admin/admin123）、老年用户（elder_li/pass123）、馆员（librarian/pass123）、普通读者（reader_xiao/pass123）。')

h2('4.2 图书借阅')
body('登录后点击导航栏"图书借阅"进入借阅页面。页面展示全部可借图书列表，可通过分类下拉框和搜索框筛选图书。点击"老年推荐"按钮可查看系统为老年用户优先推荐的疗愈书单。点击任意图书卡片弹出详情，确认后点击"借阅此书"完成借阅操作。老年用户自动享受45天借期优待。')

h2('4.3 健康资讯')
body('点击导航栏"健康资讯"进入资讯页面。系统展示全部已发布的健康科普文章，每篇文章标注了疗愈维度标签。点击文章卡片可查看全文，点击"听文章"按钮可使用浏览器语音朗读功能。点击"老年健康"标签页可查看专为老年用户精选的资讯内容。')

h2('4.4 阅读疗法')
body('点击导航栏"阅读疗法"进入专区页面。页面顶部展示三段式流程图，下方分为三个操作区域：左侧展示疗愈书单推荐，可选择疗愈维度浏览；中间展示近期疗愈活动列表，可在线报名并填写情绪基线；右侧提供疗愈效果评测表单，支持焦虑水平、睡眠质量、孤独感等五项指标的自评提交，系统自动计算综合改善指数。')

h2('4.5 数据统计')
body('点击导航栏"数据统计"进入可视化面板。页面展示8类ECharts统计图表，包括借阅趋势折线图、24小时行为分布柱状图、年龄分层饼图、资讯分类统计图、疗愈活动参与度图、疗愈情绪对比图、城乡分布图、用户活跃度排行图。页面顶部提供4类数据导出按钮，可将数据保存为CSV或Excel文件。')

h2('五、注意事项')
body('1. 首次启动前请确保已安装Python 3.9及以上版本。2. 数据库文件（db.sqlite3）请勿手动修改，以免数据丢失。3. 爬虫功能需网络连接，首次抓取可能需要较长时间。4. 老年适老化模式通过Cookie自动识别，老年用户登录后无需手动切换。')

desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
doc2.save(os.path.join(desktop, '软著申请——用户操作手册.docx'))
print('用户手册已保存')
