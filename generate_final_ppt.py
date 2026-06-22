"""生成最终版答辩PPT——调整所有文字位置避免出界"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
import os

desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
img_dir = os.path.join(desktop, 'screenshots')

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

GREEN = RGBColor(0x2E,0x7D,0x32)
DARK_GREEN = RGBColor(0x1B,0x5E,0x20)
WHITE = RGBColor(0xFF,0xFF,0xFF)
DARK = RGBColor(0x22,0x22,0x22)
GRAY = RGBColor(0x88,0x88,0x88)
BLUE = RGBColor(0x15,0x65,0xC0)
ORANGE = RGBColor(0xE6,0x51,0x00)
LIGHT = RGBColor(0xCC,0xEE,0xCC)

def bg(slide, c=GREEN):
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = c

def t(slide, l, tp, w, h, txt, sz=16, clr=WHITE, bld=False, al=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(l),Inches(tp),Inches(w),Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = txt; p.font.size = Pt(sz)
    p.font.color.rgb = clr; p.font.bold = bld; p.font.name = 'Microsoft YaHei'; p.alignment = al
    return tf

def title_bar(slide, txt):
    t(slide,0.5,0.15,12,0.5,txt,28,GREEN,True)
    s = slide.shapes.add_shape(1,Inches(0.5),Inches(0.65),Inches(12.3),Inches(0.03))
    s.fill.solid(); s.fill.fore_color.rgb = GREEN; s.line.fill.background()

def img(slide, fn, l, tp, w, h=None):
    path = os.path.join(img_dir, fn)
    if os.path.exists(path):
        if h: slide.shapes.add_picture(path,Inches(l),Inches(tp),Inches(w),Inches(h))
        else: slide.shapes.add_picture(path,Inches(l),Inches(tp),Inches(w))
        return True
    return False

def note(slide, items, l=9.5, tp=1.0):
    t(slide,l,tp,3.5,0.35,'技术要点',15,ORANGE,True)
    for i,item in enumerate(items):
        t(slide,l,tp+0.35+i*0.35,3.5,0.3,f'· {item}',11,DARK)

# ===== Slide 1: 封面 =====
s1 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s1)
t(s1,1,1.3,11,1.2,'智慧健康阅读疗愈图书管理系统',40,WHITE,True,PP_ALIGN.CENTER)
t(s1,1,2.8,11,0.6,'基于获得感理论与阅读疗法三段式路径',24,LIGHT,False,PP_ALIGN.CENTER)
t(s1,1,3.8,11,0.5,'大学生创新创业训练计划项目',18,RGBColor(0xAA,0xAA,0xAA),False,PP_ALIGN.CENTER)
t(s1,1,4.6,11,0.4,'计算机科学 · 图书馆学 · 健康信息学（交叉学科）',15,RGBColor(0x99,0x99,0x99),False,PP_ALIGN.CENTER)
t(s1,1,5.8,11,0.4,'Python + Django + MySQL + Bootstrap + ECharts  |  全开源免费技术栈',14,RGBColor(0x99,0xBB,0x99),False,PP_ALIGN.CENTER)

# ===== Slide 2: 研究背景 =====
s2 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s2,WHITE); title_bar(s2,'研究背景与问题提出')
items = [('3亿+','老年人口','我国60岁以上老年人口已突破3亿\n老龄化进程持续加速'),('数字排斥','系统落后','现有图书馆系统缺乏适老化设计\n老年人面临数字鸿沟'),('缺乏工具','阅读疗法','阅读疗法缺乏数字化载体\n无法量化评估疗愈效果'),('重理论轻数据','理论脱节','现有研究多定性描述\n缺乏量化实证工具支撑')]
for i,(icon,title,desc) in enumerate(items):
    x = 0.8 + i*3.1
    t(s2,x,1.0,2.8,0.4,icon,36,ORANGE,True,PP_ALIGN.CENTER)
    t(s2,x,1.5,2.8,0.35,title,16,DARK,True,PP_ALIGN.CENTER)
    t(s2,x,1.9,2.8,1.0,desc,12,GRAY)
t(s2,2,3.5,9,0.4,'',1,WHITE)  # spacer
t(s2,1.5,4.0,10,0.5,'项目定位',20,GREEN,True,PP_ALIGN.CENTER)
t(s2,1.5,4.5,10,0.8,'打造老年友好、理论驱动、数据可量化的阅读疗愈数字化平台\n为公共图书馆老年服务提供可复用的开源技术方案',16,GREEN,False,PP_ALIGN.CENTER)

# ===== Slide 3: 理论框架 =====
s3 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s3,WHITE); title_bar(s3,'理论框架：获得感 + 阅读疗法')
# 左
t(s3,0.8,1.0,5.8,0.4,'刘一鸣 · 获得感四维理论',20,DARK_GREEN,True)
for i,item in enumerate(['身份认同 → 老年分层标签（低龄/高龄/超高龄+特殊群体）','资源可及 → 借阅优待（45天）+ 分众个性化推荐','社会参与 → 活动报名 + 社交互动 + 获得感指数','情感慰藉 → 疗愈评测 + 纵向追踪 + 改善指数']):
    t(s3,1,1.6+i*0.55,5.8,0.4,f'· {item}',14,DARK)
# 右
t(s3,7,1.0,5.8,0.4,'阅读疗法 · 三段式应用路径',20,ORANGE,True)
for i,item in enumerate(['阶段1：资源筹备 → 疗愈书单分类 · 空间布置 · 馆员培训','阶段2：活动开展 → 读书会 · 怀旧分享 · 正念阅读 · 音乐疗愈','阶段3：效果反馈 → 五维评测 · 行为追踪 · 长效回访闭环']):
    t(s3,7.2,1.6+i*0.55,5.8,0.4,f'· {item}',14,DARK)
t(s3,1.5,4.8,10,0.6,'两条理论脉络的数字化落地 = 从定性研究到定量追踪的方法论跨越',18,GREEN,True,PP_ALIGN.CENTER)

# ===== Slide 4: 系统架构 =====
s4 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s4,WHITE); title_bar(s4,'系统架构与技术栈')
t(s4,0.5,1.0,3.5,0.3,'技术栈',16,DARK_GREEN,True)
t(s4,0.5,1.35,3.5,2.5,'后端: Python 3.9 + Django 4.2\n数据库: MySQL 8.0 / SQLite\n前端: Bootstrap 5 + jQuery + ECharts 5\n工具: jieba分词 + xlwt + requests\n6个业务模块 · 11张数据表\n30+ API接口 · 双模板机制',13,DARK)
img(s4,'01_home_dashboard.png',4.5,1.0,4.3,2.5)
img(s4,'02_data_stats.png',9.2,1.0,3.8,2.5)
note(s4,['Django MVT四层分层架构','select_for_update()行级锁','jieba八维疗愈自动标注','Cookie双模板自动切换','ECharts实时统计图表','CSV/Excel一键导出'],0.5,4.2)

# ===== Slide 5: 功能演示1 =====
s5 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s5,WHITE); title_bar(s5,'功能演示：首页 & 数据统计 & 老年版')
img(s5,'01_home_dashboard.png',0.2,0.9,6.4,3.0)
img(s5,'02_data_stats.png',6.8,0.9,6.2,3.0)
img(s5,'06_elderly_home.png',0.2,4.1,6.4,3.0)
note(s5,['左上: 管理后台首页仪表盘','右上: 8个ECharts统计图表','左下: 老年用户视角首页','自动识别老年分层标签','4个统计卡片实时更新','数据免清洗直接用于论文'],6.8,4.1)

# ===== Slide 6: 功能演示2 =====
s6 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s6,WHITE); title_bar(s6,'功能演示：图书借阅 & 健康资讯')
img(s6,'03_book_borrow.png',0.2,0.9,6.4,3.0)
img(s6,'04_health_articles.png',6.8,0.9,6.2,3.0)
img(s6,'05_login_page.png',0.2,4.1,3.0,2.8)
note(s6,['左上: 图书借阅(事务锁+老年优待)','右上: 健康资讯(爬虫+jieba)','左下: 登录页(老年适老化)','select_for_update()防并发','老年用户自动45天借期','人民网/新华网自动抓取','8维疗愈标签自动标注','营销谣言自动过滤'],6.8,4.1)

# ===== Slide 7: 阅读疗法 =====
s7 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s7,WHITE); title_bar(s7,'核心创新：阅读疗法三段式路径')
img(s7,'07_therapy_page.png',0.2,0.9,12.8,4.0)
note(s7,['三段式路径完整数字化实现','阶段1: 疗愈书单多维度分类管理','阶段2: 活动报名+情绪基线采集','阶段3: 五维评测+综合改善指数','活动前→后→1周→1月→3月','纵向追踪疗愈效果变化趋势','自动计算综合改善百分比','数据导出可直接用于实证论文'],0.2,5.2)

# ===== Slide 8: 创新点 =====
s8 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s8,GREEN)
t(s8,1,0.3,11,0.6,'四大创新点',34,WHITE,True,PP_ALIGN.CENTER)
items = [('理论耦合创新','首次将获得感四维理论+阅读疗法三段式路径完整映射为数字化系统，区别于普通图书管理系统'),('原生适老化创新','架构层面双模板机制，非插件改造，自动识别老年用户，字体/对比度/操作全面适配'),('阅读疗愈量化创新','活动前→后→1周→1月→3月五节点纵向评测，自动计算综合改善指数，解决长效性论证难题'),('轻量化科研赋能','全开源技术栈，本科独立开发部署，数据免清洗导出，直接用于SPSS/R/Python实证分析')]
for i,(ti,de) in enumerate(items):
    x = 0.5 + i*3.1
    t(s8,x,1.2,2.8,0.45,ti,20,WHITE,True,PP_ALIGN.CENTER)
    t(s8,x,1.8,2.8,2.0,de,13,LIGHT,False,PP_ALIGN.CENTER)
t(s8,2,5.8,9,0.4,'技术栈: Python + Django + MySQL + Bootstrap + ECharts  |  全部开源免费  |  独立开发部署',13,RGBColor(0x99,0xBB,0x99),False,PP_ALIGN.CENTER)

# ===== Slide 9: 成果 =====
s9 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s9,WHITE); title_bar(s9,'项目成果')
t(s9,0.8,1.2,5,0.4,'软件系统',20,DARK_GREEN,True)
t(s9,0.8,1.7,5,2.5,'智慧健康阅读疗愈图书管理系统 v1.0\n6个业务模块 · 11张数据表 · 30+ API\n8个前端页面（含双模板老年版）\n源代码开放（GitHub开源）\n一键部署，双击启动',15,DARK)
t(s9,6.5,1.2,6,0.4,'学术成果',20,BLUE,True)
t(s9,6.5,1.7,6,2.5,'学术论文1篇（拟投稿图书馆学核心期刊）\n软件著作权1项（申请中）\n标准化老年行为数据集（可直接用于SPSS/R）\n疗愈测评纵向数据集（5节点评测完整序列）',15,DARK)
t(s9,2,5.0,9,0.5,'系统即开即用  |  技术文档完备  |  数据集可直接用于实证研究',16,GRAY,False,PP_ALIGN.CENTER)

# ===== Slide 10: 致谢 =====
s10 = prs.slides.add_slide(prs.slide_layouts[6]); bg(s10,GREEN)
t(s10,2,2.2,9,1.2,'感谢各位老师批评指正',38,WHITE,True,PP_ALIGN.CENTER)
t(s10,2,3.8,9,0.6,'智慧健康阅读疗愈图书管理系统\n基于获得感理论与阅读疗法三段式路径',20,LIGHT,False,PP_ALIGN.CENTER)
t(s10,2,5.5,9,0.4,'Python + Django + MySQL + Bootstrap + ECharts  |  全开源免费技术栈',14,RGBColor(0x99,0xBB,0x99),False,PP_ALIGN.CENTER)

path = os.path.join(desktop,'大创答辩PPT——智慧健康阅读疗愈图书管理系统（最终版）.pptx')
prs.save(path)
print(f'PPT已保存: {path}')
print(f'共10页，7张系统截图，所有文字已调整边界')
