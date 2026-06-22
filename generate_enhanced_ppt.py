"""生成带系统截图的增强版答辩PPT"""
from pptx import Presentation
from pptx.util import Inches, Pt, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import os

desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
img_dir = os.path.join(desktop, 'screenshots')

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

GREEN = RGBColor(0x2E, 0x7D, 0x32)
DARK_GREEN = RGBColor(0x1B, 0x5E, 0x20)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x88, 0x88, 0x88)
BLUE = RGBColor(0x15, 0x65, 0xC0)
ORANGE = RGBColor(0xE6, 0x51, 0x00)
LIGHT_GREEN = RGBColor(0xE8, 0xF5, 0xE9)


def add_bg(slide, color=GREEN):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def add_text(slide, left, top, width, height, text, size=18, color=WHITE, bold=False, align=PP_ALIGN.LEFT):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = 'Microsoft YaHei'
    p.alignment = align
    return tf


def add_img(slide, filename, left, top, width, height=None):
    path = os.path.join(img_dir, filename)
    if os.path.exists(path):
        if height:
            slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(width), Inches(height))
        else:
            slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(width))
        return True
    return False


def add_title_bar(slide, text):
    add_text(slide, 0.5, 0.2, 12, 0.6, text, 30, GREEN, True)
    shape = slide.shapes.add_shape(1, Inches(0.5), Inches(0.8), Inches(12.3), Inches(0.03))
    shape.fill.solid(); shape.fill.fore_color.rgb = GREEN; shape.line.fill.background()


def add_tech_notes(slide, notes, left=9.5, top=1.2):
    """右侧技术要点"""
    add_text(slide, left, top, 3.5, 0.4, '技术要点', 18, ORANGE, True)
    for i, note in enumerate(notes):
        add_text(slide, left, top + 0.5 + i * 0.45, 3.5, 0.4, f'· {note}', 13, DARK)


# ============ Slide 1: 封面 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, GREEN)
add_text(slide, 1, 1.5, 11, 1.5, '智慧健康阅读疗愈图书管理系统', 44, WHITE, True, PP_ALIGN.CENTER)
add_text(slide, 1, 3.2, 11, 0.8, '基于获得感理论与阅读疗法三段式路径', 26, RGBColor(0xCC,0xFF,0xCC), False, PP_ALIGN.CENTER)
add_text(slide, 1, 4.3, 11, 0.6, '大学生创新创业训练计划项目  |  计算机科学 · 图书馆学 · 健康信息学', 18, RGBColor(0xAA,0xAA,0xAA), False, PP_ALIGN.CENTER)
add_text(slide, 1, 5.5, 11, 0.5, 'Python + Django + MySQL + Bootstrap + ECharts  |  全开源免费技术栈', 16, RGBColor(0x99,0xBB,0x99), False, PP_ALIGN.CENTER)

# ============ Slide 2: 研究背景 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_title_bar(slide, '研究背景与问题提出')
problem_data = [
    '我国60岁以上老年人口突破3亿',
    '公共图书馆数字化适老能力薄弱',
    '阅读疗法缺乏数字化载体',
    '现有研究"重理论轻数据"',
]
for i, (icon, text) in enumerate([('1', '老年人口3亿+'), ('2', '系统缺乏适老化'), ('3', '阅读疗法无数字化工具'), ('4', '理论与数据脱节')]):
    x = 0.8 + i * 3.1
    add_text(slide, x, 1.3, 2.8, 0.4, icon, 40, ORANGE, True, PP_ALIGN.CENTER)
    add_text(slide, x, 1.9, 2.8, 0.4, text, 16, DARK, True, PP_ALIGN.CENTER)
    add_text(slide, x, 2.4, 2.8, 2, problem_data[i], 13, GRAY)
add_text(slide, 2, 4.5, 9, 0.8, '项目定位：打造老年友好、理论驱动、数据可量化的阅读疗愈数字化平台', 22, GREEN, True, PP_ALIGN.CENTER)

# ============ Slide 3: 理论框架 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_title_bar(slide, '理论框架：获得感四维理论 + 阅读疗法三段式路径')
add_text(slide, 0.8, 1.3, 5.5, 0.5, '获得感四维理论（刘一鸣）', 20, DARK_GREEN, True)
items_left = ['身份认同 → 老年分层标签', '资源可及 → 借阅优待+分众推荐', '社会参与 → 活动报名+互动', '情感慰藉 → 疗愈评测+追踪']
for i, item in enumerate(items_left):
    add_text(slide, 1, 2.0 + i * 0.5, 5, 0.4, f'· {item}', 16, DARK)
add_text(slide, 7, 1.3, 5.5, 0.5, '阅读疗法三段式路径', 20, ORANGE, True)
items_right = ['阶段1：资源筹备 → 疗愈书单·空间·培训', '阶段2：活动开展 → 读书会·怀旧·正念阅读', '阶段3：效果反馈 → 心理评测·行为追踪·长效回访']
for i, item in enumerate(items_right):
    add_text(slide, 7.2, 2.0 + i * 0.5, 5.5, 0.4, f'· {item}', 16, DARK)
add_text(slide, 2, 4.5, 9, 0.8, '理论驱动 + 工程落地 = 定性研究到定量追踪的方法论跨越', 20, GREEN, True, PP_ALIGN.CENTER)

# ============ Slide 4: 系统架构 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_title_bar(slide, '系统架构与技术栈')
add_text(slide, 0.8, 1.2, 5, 0.5, '技术架构', 20, DARK_GREEN, True)
add_text(slide, 1, 1.8, 5, 3.5, 'Python 3.9 + Django 4.2 LTS\nMySQL 8.0 / SQLite\nBootstrap 5 + jQuery + ECharts 5\njieba分词 + xlwt + requests爬虫\n6个业务模块 · 11张数据表\n30+ API接口 · 双模板机制', 16, DARK)
add_img(slide, '01_home_dashboard.png', 6.5, 1.2, 6.2, 3.5)
add_tech_notes(slide, ['Django MVT四层架构', 'select_for_update()事务锁', 'jieba八维疗愈标签', 'Cookie双模板自动切换', 'ECharts实时统计图表', 'CSV/Excel一键导出'], left=6.5, top=5)

# ============ Slide 5: 功能演示页1 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_title_bar(slide, '功能演示：首页仪表盘 & 数据统计')
add_img(slide, '01_home_dashboard.png', 0.3, 1.0, 6.3, 3.0)
add_img(slide, '02_data_stats.png', 6.8, 1.0, 6.2, 3.0)
add_img(slide, '06_elderly_home.png', 0.3, 4.2, 6.3, 3.0)
add_tech_notes(slide, ['左上: 管理后台首页', '右上: 科研数据可视化中心', '左下: 老年用户视角首页', '自动识别老年分层标签', '4个统计卡片实时更新', '8个ECharts图表实时渲染', 'CSV/Excel一键导出', '免清洗直接用于论文分析'], left=7, top=4.2)

# ============ Slide 6: 功能演示页2 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_title_bar(slide, '功能演示：图书借阅 & 健康资讯')
add_img(slide, '03_book_borrow.png', 0.3, 1.0, 6.3, 3.0)
add_img(slide, '04_health_articles.png', 6.8, 1.0, 6.2, 3.0)
add_img(slide, '05_login_page.png', 0.3, 4.2, 3.0, 2.5)
add_tech_notes(slide, ['左上: 图书借阅（事务锁+老年优待）', '右上: 健康资讯（爬虫+jieba标签）', '左下: 登录页（老年适老化设计）', 'select_for_update()防并发超借', '老年用户自动享受45天借期', '人民网/新华网自动抓取资讯', '8维疗愈标签自动标注', '营销谣言自动过滤'], left=6.8, top=4.2)

# ============ Slide 7: 阅读疗法核心演示 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_title_bar(slide, '核心创新：阅读疗法三段式路径')
add_img(slide, '07_therapy_page.png', 0.3, 1.0, 12.7, 4.0)
add_tech_notes(slide, ['三段式路径完整数字化', '阶段1: 疗愈书单多维度管理', '阶段2: 活动报名+情绪基线', '阶段3: 五维评测+改善指数', '活动前→后→1周→1月→3月', '纵向追踪疗愈效果变化', '自动计算综合改善百分比'], left=0.3, top=5.3)

# ============ Slide 8: 创新点 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, GREEN)
add_text(slide, 1, 0.5, 11, 0.8, '四大创新点', 36, WHITE, True, PP_ALIGN.CENTER)
innovations = [
    ('理论耦合创新', '首次将获得感理论+阅读疗法\n完整映射为数字化系统'),
    ('原生适老化创新', '架构层面双模板机制\n非插件改造，全面适老适配'),
    ('阅读疗愈量化创新', '五节点纵向评测链\n解决长效性数据缺失'),
    ('轻量化科研赋能', '全开源技术栈，本科独立开发\n数据免清洗直接用于论文'),
]
for i, (title, desc) in enumerate(innovations):
    x = 0.5 + i * 3.1
    add_text(slide, x, 1.6, 2.8, 0.5, title, 22, WHITE, True, PP_ALIGN.CENTER)
    add_text(slide, x, 2.4, 2.8, 2.5, desc, 15, RGBColor(0xCC,0xEE,0xCC), False, PP_ALIGN.CENTER)

# ============ Slide 9: 成果 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_title_bar(slide, '项目成果')
add_text(slide, 0.8, 1.3, 5.5, 0.5, '软件系统', 22, DARK_GREEN, True)
add_text(slide, 1, 1.9, 5.5, 3, '智慧健康阅读疗愈图书管理系统 v1.0\n6个业务模块 · 11张数据表 · 30+ API\n8个前端页面（含老年版）\n源代码开放（GitHub开源）\n一键部署，双击启动', 16, DARK)
add_text(slide, 7, 1.3, 5.5, 0.5, '学术成果', 22, BLUE, True)
add_text(slide, 7.2, 1.9, 5.5, 3, '学术论文1篇（拟投稿图书馆学核心期刊）\n软件著作权1项（申请中）\n标准化老年行为数据集\n疗愈测评纵向数据集\n免清洗，可直接用于SPSS/R/Python', 16, DARK)
add_text(slide, 2, 5.5, 9, 0.5, '开源地址：GitHub  |  技术文档完备  |  系统即开即用', 16, GRAY, False, PP_ALIGN.CENTER)

# ============ Slide 10: 致谢 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, GREEN)
add_text(slide, 2, 2.5, 9, 1.5, '感谢各位老师批评指正', 40, WHITE, True, PP_ALIGN.CENTER)
add_text(slide, 2, 4.2, 9, 0.8, '智慧健康阅读疗愈图书管理系统\nPython + Django + MySQL + Bootstrap + ECharts', 20, RGBColor(0xCC,0xEE,0xCC), False, PP_ALIGN.CENTER)

path = os.path.join(desktop, '大创答辩PPT——智慧健康阅读疗愈图书管理系统（带截图）.pptx')
prs.save(path)
print(f'PPT已保存: {path}')
print('共10页，包含7张系统截图')
