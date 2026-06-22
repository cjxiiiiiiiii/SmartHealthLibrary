"""生成大创答辩PPT"""
from pptx import Presentation
from pptx.util import Inches, Pt, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import os

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# 颜色方案
GREEN = RGBColor(0x2E, 0x7D, 0x32)
DARK_GREEN = RGBColor(0x1B, 0x5E, 0x20)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x22, 0x22, 0x22)
GRAY = RGBColor(0x88, 0x88, 0x88)
BLUE = RGBColor(0x15, 0x65, 0xC0)
ORANGE = RGBColor(0xE6, 0x51, 0x00)


def add_bg(slide, color=GREEN):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text_box(slide, left, top, width, height, text, font_size=18, color=WHITE, bold=False, alignment=PP_ALIGN.LEFT, font_name='Microsoft YaHei'):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return tf


def add_subtitle(slide, text, top=3.5):
    add_text_box(slide, 1, top, 11, 1, text, 24, RGBColor(0xCC, 0xCC, 0xCC), False, PP_ALIGN.CENTER)


def add_body_lines(slide, lines, left=1.5, top=1.5, font_size=20, color=DARK, spacing=0.55):
    tf = add_text_box(slide, left, top, 10, 5, '', font_size, color)
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.font.name = 'Microsoft YaHei'
        p.space_after = Pt(12)
        if line.startswith('  ') or line.startswith('  -'):
            p.level = 1


# ============ Slide 1: 封面 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
add_bg(slide, GREEN)
add_text_box(slide, 1.5, 1.5, 10, 1.5, '智慧健康阅读疗愈图书管理系统', 44, WHITE, True, PP_ALIGN.CENTER)
add_text_box(slide, 1.5, 3.2, 10, 0.8, '基于获得感理论与阅读疗法三段式路径', 26, RGBColor(0xCC, 0xFF, 0xCC), False, PP_ALIGN.CENTER)
add_text_box(slide, 1.5, 4.5, 10, 0.6, '大学生创新创业训练计划项目', 20, RGBColor(0xAA, 0xAA, 0xAA), False, PP_ALIGN.CENTER)
add_text_box(slide, 1.5, 5.8, 10, 0.5, '计算机科学与技术 · 图书馆学 · 健康信息学（交叉学科）', 16, RGBColor(0x99, 0x99, 0x99), False, PP_ALIGN.CENTER)

# ============ Slide 2: 研究背景 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_text_box(slide, 0.8, 0.3, 11, 0.8, '研究背景与问题提出', 32, GREEN, True, PP_ALIGN.LEFT)
# 分隔线
shape = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(11.5), Inches(0.03))
shape.fill.solid(); shape.fill.fore_color.rgb = GREEN; shape.line.fill.background()
add_body_lines(slide, [
    '▎社会背景',
    '  · 我国60岁以上老年人口突破3亿，老龄化进程加速',
    '  · 公共图书馆承载为老服务使命，但数字化适老能力薄弱',
    '',
    '▎三大核心痛点',
    '  ① 现有图书馆系统缺乏适老化设计 → 老年人数字排斥',
    '  ② 阅读疗法缺乏数字化载体 → 无法量化评估效果',
    '  ③ 理论研究与工程实践脱节 → 缺乏实证数据支撑',
    '',
    '▎项目定位',
    '  打造一款老年友好、理论驱动、数据可量化的阅读疗愈数字化平台',
], left=1, top=1.5, font_size=18)

# ============ Slide 3: 理论框架 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_text_box(slide, 0.8, 0.3, 11, 0.8, '理论框架：获得感 + 阅读疗法三段式', 32, GREEN, True, PP_ALIGN.LEFT)
shape = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(11.5), Inches(0.03))
shape.fill.solid(); shape.fill.fore_color.rgb = GREEN; shape.line.fill.background()

# 左半部分
add_text_box(slide, 0.8, 1.5, 5.5, 0.5, '刘一鸣 · 获得感四维理论', 22, DARK_GREEN, True, PP_ALIGN.LEFT)
add_body_lines(slide, [
    '  身份认同 → 老年分层标签（低龄/高龄/超高龄）',
    '  资源可及 → 借阅优待 + 分众推荐',
    '  社会参与 → 活动报名 + 社交互动',
    '  情感慰藉 → 疗愈评测 + 纵向追踪',
], left=0.8, top=2.2, font_size=17)

# 右半部分
add_text_box(slide, 7, 1.5, 5.5, 0.5, '阅读疗法 · 三段式路径', 22, ORANGE, True, PP_ALIGN.LEFT)
add_body_lines(slide, [
    '  阶段1：资源筹备 → 疗愈书单·空间·培训',
    '  阶段2：活动开展 → 读书会·怀旧·正念',
    '  阶段3：效果反馈 → 评测·追踪·闭环',
], left=7, top=2.2, font_size=17)

# 底部总结
add_text_box(slide, 2, 4.5, 9, 0.8, '理论驱动 + 工程落地 = 从定性研究到定量追踪的方法论跨越', 20, GREEN, True, PP_ALIGN.CENTER)

# ============ Slide 4: 系统架构 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_text_box(slide, 0.8, 0.3, 11, 0.8, '系统架构与技术栈', 32, GREEN, True, PP_ALIGN.LEFT)
shape = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(11.5), Inches(0.03))
shape.fill.solid(); shape.fill.fore_color.rgb = GREEN; shape.line.fill.background()

add_body_lines(slide, [
    '▎技术栈',
    '  后端：Python 3.9 + Django 4.2 LTS + MySQL 8.0',
    '  前端：Bootstrap 5 + jQuery + ECharts 5',
    '  工具：jieba分词 + xlwt + requests爬虫 + BeautifulSoup',
    '',
    '▎6大业务模块',
    '  user（用户+老年分层）  book（图书+疗愈书单）',
    '  borrow（借阅+事务锁）  health（资讯+爬虫+jieba）',
    '  logrecord（行为日志+ECharts）  reading_therapy（阅读疗法核心）',
    '',
    '▎11张数据表 · 30+ API接口 · 双模板适老化机制',
], left=1, top=1.5, font_size=18)

# ============ Slide 5: 核心功能演示 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_text_box(slide, 0.8, 0.3, 11, 0.8, '核心功能演示', 32, GREEN, True, PP_ALIGN.LEFT)
shape = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(11.5), Inches(0.03))
shape.fill.solid(); shape.fill.fore_color.rgb = GREEN; shape.line.fill.background()

features = [
    ('登录页：老年用户自动识别', '60岁自动标记，分层标签展示'),
    ('首页：数据看板 + 分层推荐', '4个统计卡片 + 借阅/情绪双图表'),
    ('图书借阅：事务锁 + 老年优待', 'select_for_update() 防超借，45天借期'),
    ('健康资讯：爬虫 + jieba疗愈标签', '人民网/新华网抓取，8维疗愈自动标注'),
    ('阅读疗法：三段式流程', '书单→活动→评测，完整闭环'),
    ('数据统计：8个ECharts图表', 'CSV/Excel导出，直接用于SPSS分析'),
]
for i, (title, desc) in enumerate(features):
    y = 1.5 + i * 0.85
    add_text_box(slide, 1, y, 3.5, 0.4, title, 18, DARK, True)
    add_text_box(slide, 4.5, y, 7, 0.4, desc, 16, GRAY)

# ============ Slide 6: 创新点 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, GREEN)
add_text_box(slide, 0.8, 0.5, 11, 0.8, '四大创新点', 36, WHITE, True, PP_ALIGN.CENTER)

innovations = [
    ('理论耦合创新', '首次将获得感四维理论+阅读疗法三段式路径\n完整映射为数字化系统，区别于普通图书管理系统'),
    ('原生适老化创新', '架构层面双模板机制，非插件改造\n自动识别老年用户，字体/对比度/操作全面适配'),
    ('阅读疗愈量化创新', '活动前→后→1周→1月→3月五节点纵向评测\n自动计算综合改善指数，解决长效性论证难题'),
    ('轻量化科研赋能', '全开源技术栈，本科独立开发部署\n数据免清洗导出，直接用于SPSS/R/Python实证分析'),
]
for i, (title, desc) in enumerate(innovations):
    x = 0.5 + i * 3.1
    add_text_box(slide, x, 1.6, 2.8, 0.5, title, 22, WHITE, True, PP_ALIGN.CENTER)
    add_text_box(slide, x, 2.3, 2.8, 3.5, desc, 14, RGBColor(0xCC, 0xEE, 0xCC), False, PP_ALIGN.CENTER)

add_text_box(slide, 2, 6, 9, 0.6, '技术栈：Python + Django + MySQL + Bootstrap + ECharts  |  全部开源免费', 14, RGBColor(0x99, 0xBB, 0x99), False, PP_ALIGN.CENTER)

# ============ Slide 7: 成果 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_text_box(slide, 0.8, 0.3, 11, 0.8, '项目成果', 32, GREEN, True, PP_ALIGN.LEFT)
shape = slide.shapes.add_shape(1, Inches(0.8), Inches(1.1), Inches(11.5), Inches(0.03))
shape.fill.solid(); shape.fill.fore_color.rgb = GREEN; shape.line.fill.background()

add_body_lines(slide, [
    '▎软件系统',
    '  ✓ 智慧健康阅读疗愈图书管理系统 v1.0（完整可运行）',
    '  ✓ 6个业务模块 · 11张数据表 · 30+ API接口 · 8个前端页面',
    '  ✓ 源代码开放（GitHub开源）',
    '',
    '▎学术成果',
    '  ✓ 学术论文1篇（拟投稿《图书馆学研究》）',
    '  ✓ 软件著作权1项（申请中）',
    '',
    '▎数据集',
    '  ✓ 标准化老年阅读行为 + 疗愈测评数据集',
    '  ✓ 免清洗，可直接用于SPSS/R/Python统计分析',
], left=1, top=1.5, font_size=20)

# ============ Slide 8: 总结 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, GREEN)
add_text_box(slide, 1, 2, 11, 1.5, '为老年阅读疗愈提供了\n可量化、可复用的数字化解决方案', 36, WHITE, True, PP_ALIGN.CENTER)
add_text_box(slide, 1, 4.5, 11, 1, '未来方向：社区图书馆实际部署 · 扩大样本量实证研究 · 多中心随机对照试验', 18, RGBColor(0xCC, 0xEE, 0xCC), False, PP_ALIGN.CENTER)

# ============ Slide 9: 致谢 ============
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, GREEN)
add_text_box(slide, 2, 2.5, 9, 1.5, '感谢各位老师批评指正', 40, WHITE, True, PP_ALIGN.CENTER)
add_text_box(slide, 2, 4.5, 9, 0.8, '智慧健康阅读疗愈图书管理系统\n基于获得感理论与阅读疗法三段式路径', 20, RGBColor(0xCC, 0xEE, 0xCC), False, PP_ALIGN.CENTER)

# 保存
desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
path = os.path.join(desktop, '大创答辩PPT——智慧健康阅读疗愈图书管理系统.pptx')
prs.save(path)
print(f'PPT已保存: {path}')
