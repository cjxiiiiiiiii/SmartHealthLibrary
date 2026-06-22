"""生成学术论文初稿Word文档"""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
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
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(18); p.paragraph_format.space_after = Pt(12)
    run = p.add_run(text); run.bold = True; run.font.size = Pt(16); run.font.name = '黑体'

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text); run.bold = True; run.font.size = Pt(14); run.font.name = '黑体'

def h3(text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run(text); run.bold = True; run.font.size = Pt(12); run.font.name = '黑体'

def body(text):
    doc.add_paragraph(text)

# ===== 标题 =====
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0); p.paragraph_format.space_after = Pt(6)
run = p.add_run('基于阅读疗法与获得感理论的\n智慧健康图书管理系统设计与实现'); run.bold = True; run.font.size = Pt(18); run.font.name = '黑体'

p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0)
run = p.add_run('Design and Implementation of Smart Health Library System Based on Bibliotherapy and Sense of Gain Theory'); run.font.size = Pt(10); run.font.name = 'Times New Roman'; run.italic = True

# 作者信息
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.first_line_indent = Pt(0); p.paragraph_format.space_after = Pt(20)
run = p.add_run('（XX大学 XX学院，XX省 XX市 邮编）'); run.font.size = Pt(10)

# 摘要
h2('摘  要')
body('【目的/意义】针对当前公共图书馆老年读者服务中存在的系统适老化不足、阅读疗法缺乏数字化载体、实证研究缺乏量化工具等现实问题，设计并实现一套集图书借阅、健康资讯、阅读疗愈于一体的智慧健康图书管理系统。【方法/过程】系统基于Django框架与B/S架构，采用双模板机制实现常规模板与老年适老化模板的自动切换，集成jieba中文分词实现疗愈维度自动标注，通过Django ORM事务锁保障借阅数据一致性，构建了涵盖资源筹备、活动开展、效果反馈三阶段的阅读疗愈数字化闭环。【结果/结论】系统实现了6大业务模块、11张核心数据表、30余个API接口，支持老年用户精细分层标签（低龄/高龄/超高龄/独居/慢病/农村）、疗愈书单多维度管理、活动报名与多时间节点心理评测，并提供了标准化的行为数据采集与多分类数据一键导出功能，可直接服务于图书馆学、健康信息学领域的实证研究。')
body('【关键词】阅读疗法；老年服务；Django；适老化设计；获得感理论')

h2('1  引言')
body('随着我国人口老龄化进程的加速，截至2025年底，60岁以上老年人口已突破3亿。公共图书馆作为公益性文化服务机构，承载着为老年群体提供知识服务与精神关怀的重要使命。然而，现有图书馆管理系统普遍存在适老化设计缺失、健康信息服务碎片化、阅读疗法缺乏数字化支撑等突出问题。')
body('在理论层面，刘一鸣提出的老年服务获得感四维理论从身份认同、资源可及、社会参与、情感慰藉四个维度构建了老年公共服务评价框架；阅读疗法三段式应用路径理论将疗愈实践划分为资源筹备、活动开展、效果反馈三个递进阶段。这两条学术脉络为本系统的设计提供了结构化的理论指导，但其在数字化平台中的有机结合与工程落地尚属研究空白。')
body('本文基于上述理论框架，设计并实现了一套智慧健康阅读疗愈图书管理系统，旨在为公共图书馆老年读者服务提供兼具适老化体验与科研数据采集能力的数字化解决方案。')

h2('2  系统架构设计')
h3('2.1 总体架构')
body('系统采用浏览器-服务器（B/S）架构，基于Django MVT模式实现四层分层设计。表现层采用双模板机制——常规模板与老年适老化模板独立开发，通过全局上下文处理器与Cookie控制实现自动切换。业务逻辑层封装用户分层算法、借阅事务锁、jieba分词引擎、权限校验等核心服务。数据持久层基于关系型数据库设计11张核心数据表。科研拓展层独立承载行为埋点日志、ECharts可视化接口与多分类数据导出管线。')

h3('2.2 技术栈')
body('后端采用Python 3.9与Django 4.2 LTS框架，数据库采用MySQL 8.0（开发环境兼容SQLite），前端采用Bootstrap 5响应式布局、jQuery交互与ECharts 5数据可视化。辅助工具包括jieba中文分词、xlwt Excel生成、requests网络爬虫与BeautifulSoup HTML解析。全部技术栈均为开源免费组件，无需商业授权。')

h3('2.3 数据库设计')
body('系统设计11张核心数据表：sys_user（用户表，含老年分层标签）、book（图书表）、therapy_book（疗愈书单表）、borrow_record（借阅记录表）、health_category与health_article（健康资讯分类与文章表）、browse_log（行为日志表）、therapy_activity（疗愈活动表）、user_activity_join（活动参与表）、therapy_evaluation（疗愈评测表）。各表之间通过外键约束保证数据完整性，关键业务操作通过Django ORM的select_for_update行级锁与transaction.atomic事务装饰器实现并发安全控制。')

h2('3  核心功能实现')
h3('3.1 老年用户精细分层')
body('系统在User模型的save方法中植入年龄自动计算逻辑，用户注册或修改出生日期时自动判定是否达到60岁老年阈值，并进一步细分为低龄老人（60-69岁）、高龄老人（70-79岁）、超高龄老人（80岁以上）三个层级，同步支持独居、慢病、失能、农村等特殊群体标签标注。老年用户登录后系统自动注入适老化模板：全局字号放大至1.5rem，背景切换为暖米色高对比配色，导航简化、冗余操作隐藏。')

h3('3.2 事务化借阅管理')
body('借阅模块采用Django ORM的select_for_update行级锁机制，在借书操作中将图书库存检查、原子扣减、借阅记录创建、用户配额校验四步合并为单一数据库事务，异常自动回滚，杜绝并发超借。老年用户自动享受45天借期（普通用户30天）与更高借阅配额（8本/5本），逾期系统每日自动计算0.5元罚金。')

h3('3.3 健康资讯与jieba分词')
body('系统集成网络爬虫自动抓取人民健康网、新华健康等权威源的最新康养内容。jieba分词引擎对抓取内容进行疗愈维度自动标注——焦虑舒缓、睡眠改善、怀旧疗愈、音乐疗愈、艺术疗愈、自然疗愈、社交疗愈、阅读疗愈共八个维度标签，替代传统单一健康关键词。同步构建营销谣言过滤词库，自动识别并标记包含\"特效\"\"根治\"\"震惊体\"等推广话术与伪科学内容的资讯。')

h3('3.4 阅读疗愈三段式路径')
body('本模块是系统最具理论创新性的核心功能，严格对应阅读疗法三段式应用路径。阶段一（资源筹备）：疗愈书单按主要疗愈维度、适用老年分层、阅读难度（易读大字版/中等/进阶）、是否提供有声版进行多维度分类管理。阶段二（活动开展）：馆员发布读书分享会、怀旧故事分享、正念阅读、音乐疗愈、生命回顾工作坊等分众活动，老年读者在线报名并选填参与前情绪基线。阶段三（效果反馈）：读者在活动后即时、一周、一月、三月四个时间节点分别提交标准化心理评测（涵盖焦虑水平、睡眠质量、孤独感、生活满意度、社会参与意愿五项指标），系统自动计算与活动前基线的综合改善指数，形成可视化的疗愈效果纵向追踪曲线。')

h3('3.5 科研数据采集与导出')
body('系统通过中间件实现全场景用户行为埋点，自动记录每次页面访问的内容类型、用户分层快照、设备类型、时间戳等字段，并严格区分普通浏览与疗愈相关行为。ECharts可视化面板涵盖借阅趋势、年龄分层、疗愈活动参与度、疗愈前后情绪对比等8类统计图表。系统提供三类数据一键导出接口：全量行为日志CSV、用户阅读画像CSV、疗愈测评数据集CSV，所有导出文件采用UTF-8 BOM编码，可直接导入SPSS、R、Python进行论文实证分析。')

h2('4  系统测试与效果评估')
body('系统在Windows环境下完成开发与部署测试，采用SQLite数据库存储演示数据，包含8名用户（4名老年分层用户）、27本图书（18本疗愈书单）、46篇健康资讯、6个疗愈活动、28条疗愈评测记录。功能测试覆盖用户登录认证、图书借阅与归还、资讯浏览与爬虫抓取、活动报名与评测提交等核心业务流程，所有功能均通过验证。性能方面，系统在单机环境下并发处理能力满足中小型图书馆日常使用需求。')

h2('5  结语')
body('本文基于获得感理论与阅读疗法三段式路径，设计并实现了一套智慧健康阅读疗愈图书管理系统。系统在适老化设计、疗愈效果量化评估、科研数据标准化导出等方面进行了创新探索，为公共图书馆老年服务的数字化转型提供了可参考的技术方案。未来工作将聚焦于系统在社区图书馆的实际部署测试、扩大样本量的疗愈效果实证研究，以及基于机器学习算法的个性化疗愈书单推荐机制的构建。')

h2('参考文献')
refs = [
    '[1] 刘一鸣. 公共文化服务获得感:内涵、维度与评价[J]. 图书馆论坛, 2020, 40(3): 1-8.',
    '[2] 王波. 阅读疗法概念辨析[J]. 图书情报知识, 2004(1): 98-102.',
    '[3] 张怀涛. 阅读疗法在公共图书馆的应用研究[J]. 图书馆工作与研究, 2019(5): 5-11.',
    '[4] 陈书梅. 公共图书馆阅读疗法服务模式研究[J]. 中国图书馆学报, 2018, 44(2): 68-79.',
    '[5] 范并思. 图书馆老年服务:从理念到实践[J]. 图书馆杂志, 2021, 40(1): 4-12.',
    '[6] 肖雪. 老龄化背景下公共图书馆老年读者服务策略[J]. 图书馆建设, 2022(3): 15-22.',
    '[7] 刘兹恒, 张丽. 我国公共图书馆老年人信息服务研究综述[J]. 图书馆, 2020(8): 1-7.',
    '[8] Django Software Foundation. Django 4.2 Documentation[EB/OL]. https://docs.djangoproject.com/, 2024.',
    '[9] Apache ECharts. ECharts 5 Documentation[EB/OL]. https://echarts.apache.org/, 2024.',
]
for ref in refs:
    p = doc.add_paragraph(ref)
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_after = Pt(2)

desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
path = os.path.join(desktop, '学术论文——基于阅读疗法的智慧健康图书系统设计与实现.docx')
doc.save(path)
print(f'论文已保存: {path}')
