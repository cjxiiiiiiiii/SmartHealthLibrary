"""生成大创申报书Word文档"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

doc = Document()
for s in doc.sections:
    s.top_margin = Cm(2.54); s.bottom_margin = Cm(2.54)
    s.left_margin = Cm(3.17); s.right_margin = Cm(3.17)

style = doc.styles['Normal']
style.font.name = '宋体'; style.font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.first_line_indent = Pt(24)

def h1(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(12)
    run = p.add_run(text); run.bold = True; run.font.size = Pt(16); run.font.name = '黑体'

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text); run.bold = True; run.font.size = Pt(14); run.font.name = '黑体'

def body(text):
    p = doc.add_paragraph(text)

def table_row(items):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run('    '.join(items))
    run.font.size = Pt(11)

# =========== 封面 ===========
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
p.paragraph_format.space_after = Pt(40)
run = p.add_run('大学生创新创业训练计划项目\n申报书'); run.bold = True; run.font.size = Pt(22); run.font.name = '黑体'

info_table = [
    ('项目名称', '智慧健康阅读疗愈图书管理系统——基于获得感理论与阅读疗法三段式路径'),
    ('项目类型', '创新训练项目'),
    ('所属学科', '计算机科学与技术 / 图书馆学 / 健康信息学（交叉学科）'),
    ('负责人', '（填写姓名）'),
    ('指导教师', '（填写姓名 职称）'),
    ('申报单位', '（填写学院名称）'),
    ('研究周期', '12个月'),
]
for label, value in info_table:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run(f'{label}：{value}')
    run.font.size = Pt(12)

doc.add_page_break()

# =========== 一、立项依据 ===========
h1('一、立项依据与研究意义')

h2('1.1 现实背景')
body('随着我国人口老龄化进程加速，截至2025年底60岁以上老年人口已突破3亿。公共图书馆作为公益性文化服务机构，承载着为老年群体提供知识服务与精神关怀的重要使命。然而，当前图书馆管理系统普遍存在三重结构性困境：其一，系统界面缺乏适老化设计，老年人面临字号过小、操作复杂等数字排斥问题；其二，图书馆健康信息服务长期停留在纸质宣传册阶段，缺少与业务系统联动的线上康养资讯模块，难以实现精准分众推送；其三，阅读疗法作为一种低成本、高可及性的老年心理干预手段，在国内图书馆实践中缺乏承载资源建设、活动组织与效果量化评估的一体化信息系统。')

h2('1.2 理论依据')
body('本项目的理论基础来源于两条学术脉络。一是刘一鸣提出的老年服务获得感四维理论，从身份认同、资源可及、社会参与、情感慰藉四个维度构建了老年公共服务评价框架。二是阅读疗法三段式应用路径理论，将疗愈实践划分为资源筹备、活动开展、效果反馈三个递进阶段。上述理论为本系统的用户分层标签体系、差异化服务策略、业务流程设计提供了结构化的理论指导，其在数字化平台中的有机结合与工程落地，是当前图书馆学与健康信息学交叉领域的研究空白。')

h2('1.3 研究意义')
body('本项目的理论意义在于首次将获得感理论与阅读疗法理论系统性地映射为一套可操作的数字化平台，为老年公共服务的量化研究提供了可复用的技术方案。实践意义在于为公共图书馆提供了一款集图书借阅、健康资讯推送、阅读疗愈活动管理于一体的开源系统，可直接部署于社区图书馆或养老机构，服务于日益增长的老年读者群体。')

doc.add_page_break()

# =========== 二、研究内容 ===========
h1('二、研究内容与技术路线')

h2('2.1 研究目标')
body('本项目拟开发一套基于Django框架的智慧健康阅读疗愈图书管理系统，实现以下核心目标：（1）构建老年用户精细分层标签体系，自动识别60岁以上用户并按低龄(60-69)、高龄(70-79)、超高龄(80+)进行细分；（2）实现图书借阅、健康资讯、阅读疗愈活动全流程线上化；（3）建立标准化行为数据采集与疗愈效果量化评估体系，为实证研究提供数据支撑。')

h2('2.2 系统架构')
body('系统采用B/S架构与Django MVT四层分层设计。表现层采用双模板机制，常规模板与老年适老化模板独立开发，通过中间件自动识别切换。业务逻辑层封装用户分层算法、借阅事务锁、jieba分词引擎、权限校验等核心服务。数据持久层基于关系型数据库设计十一张核心数据表。科研拓展层独立承载行为埋点日志、ECharts可视化接口与多分类数据导出管线。')

h2('2.3 核心功能模块')
body('（1）用户分层与适老化模块：自定义User模型，save()方法自动计算年龄并标记老年分层标签（低龄/高龄/超高龄/独居/慢病/农村），登录后自动适配大字号高对比度界面。')
body('（2）图书借阅模块：采用Django ORM的select_for_update行级锁实现事务化借阅操作，杜绝并发超借；老年用户自动享受45天借期优待与更高借阅配额；逾期系统每日自动计算0.5元罚金。')
body('（3）健康资讯模块：集成网络爬虫自动抓取人民健康网、新华健康等权威源康养内容；jieba分词引擎实现焦虑舒缓、睡眠改善、怀旧疗愈等八维疗愈标签自动标注，同步过滤营销谣言。')
body('（4）阅读疗愈模块（核心创新）：严格对应阅读疗法三段式路径。阶段一（资源筹备）：疗愈书单按维度、分层、难度多维度分类管理；阶段二（活动开展）：馆员发布读书会、怀旧分享、音乐疗愈等活动，老年读者在线报名并记录情绪基线；阶段三（效果反馈）：活动后即时、一周、一月、三月四节点标准化心理评测（焦虑/睡眠/孤独/满意度/社会参与五维指标），自动计算综合改善指数。')
body('（5）科研数据模块：中间件全场景行为埋点，严格区分普通浏览与疗愈行为；8类ECharts统计图表；三类CSV/Excel一键导出接口，数据集免清洗可直接导入SPSS/R/Python进行统计分析。')

h2('2.4 技术栈')
body('后端：Python 3.9 + Django 4.2 LTS；数据库：MySQL 8.0 / SQLite；前端：Bootstrap 5 + jQuery + ECharts 5；工具：jieba中文分词 + xlwt Excel生成 + requests爬虫 + BeautifulSoup解析。全部采用开源免费技术栈，无第三方付费框架依赖。')

doc.add_page_break()

# =========== 三、创新点 ===========
h1('三、项目创新点')

h2('3.1 理论耦合创新')
body('将图书馆学领域的获得感四维理论与阅读疗法三段式路径完整映射为软件系统的数据结构与业务流程，使理论研究获得可操作、可验证的数字化载体，区别于通用图书管理系统的简单复刻。获得感四维指标在用户模型中量化为可累积更新的浮点指数，实现从定性描述到定量追踪的方法论跨越。')

h2('3.2 原生适老化创新')
body('在系统架构设计阶段即规划两套独立模板目录，从CSS变量、表单尺寸、导航结构、内容密度四个维度进行系统性适老化重构。老年用户无需任何手动设置，系统自动识别并注入适配界面，为公共图书馆适老化数字服务提供了可复用的技术方案。')

h2('3.3 阅读疗愈量化创新')
body('构建了"活动前基线—活动后即时—多时间节点回访"的完整纵向测评链，五项心理指标的前后对比与综合改善指数自动计算，为论证阅读疗法长效性提供了标准化数据采集工具，解决了现有研究"重理论、轻数据"的方法论困境。')

h2('3.4 轻量化科研赋能')
body('系统采用全开源技术栈，无需MySQL企业版、商业BI工具或付费云服务，一名本科学生即可独立完成全栈开发与部署。内置标准化数据导出功能，研究者无需二次清洗即可直接投入统计分析，显著降低了图书馆学实证研究的数字化门槛。')

doc.add_page_break()

# =========== 四、预期成果 ===========
h1('四、预期成果')
body('1. 完成"智慧健康阅读疗愈图书管理系统"软件一套，包含6个业务模块、11张数据表、30+API接口、8个前端页面，源代码开放。')
body('2. 撰写学术论文1篇，拟投稿《图书馆学研究》《图书馆论坛》等期刊。')
body('3. 申请软件著作权1项。')
body('4. 产出一套可直接用于实证分析的老年阅读行为与疗愈测评标准化数据集。')

h1('五、研究进度安排')
table_row(['阶段', '时间', '主要工作'])
table_row(['第一阶段', '第1-3月', '需求分析、系统架构设计、数据库建模、原型开发'])
table_row(['第二阶段', '第4-6月', '核心业务模块开发（借阅/资讯/用户分层）、前端页面实现'])
table_row(['第三阶段', '第7-9月', '阅读疗法模块开发（活动/评测/推荐）、jieba分词集成'])
table_row(['第四阶段', '第10-11月', '系统测试、Bug修复、部署文档撰写、数据采集'])
table_row(['第五阶段', '第12月', '论文撰写、项目结题答辩'])

# =========== 六、参考文献 ===========
h1('六、主要参考文献')
refs = [
    '[1] 刘一鸣. 公共文化服务获得感:内涵、维度与评价[J]. 图书馆论坛, 2020.',
    '[2] 王波. 阅读疗法概念辨析[J]. 图书情报知识, 2004.',
    '[3] 张怀涛. 阅读疗法在公共图书馆的应用研究[J]. 图书馆工作与研究, 2019.',
    '[4] 陈书梅. 公共图书馆阅读疗法服务模式研究[J]. 中国图书馆学报, 2018.',
    '[5] 范并思. 图书馆老年服务:从理念到实践[J]. 图书馆杂志, 2021.',
    '[6] 肖雪. 老龄化背景下公共图书馆老年读者服务策略[J]. 图书馆建设, 2022.',
    '[7] Django Software Foundation. Django 4.2 Documentation[EB/OL]. 2024.',
    '[8] Apache ECharts. ECharts 5 Documentation[EB/OL]. 2024.',
]
for ref in refs:
    p = doc.add_paragraph(ref)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(2)

# 保存
desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
path = os.path.join(desktop, '大创项目申报书——智慧健康阅读疗愈图书管理系统.docx')
doc.save(path)
print(f'已保存到: {path}')
