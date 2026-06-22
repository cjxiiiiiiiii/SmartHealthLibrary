"""
一键初始化演示数据
用法: python manage.py init_demo
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import random, json


class Command(BaseCommand):
    help = '一键初始化所有演示数据（用户/图书/资讯/活动/评测）'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('[DEMO] 开始初始化演示数据...'))

        # 1. 用户
        self._create_users()

        # 2. 图书 + 疗愈书单
        self._create_books()

        # 3. 健康资讯
        self._create_articles()

        # 4. 疗愈活动 + 报名 + 评测
        self._create_therapy()

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('[DEMO] 初始化完成!'))
        self.stdout.write('  登录账号: admin / admin123 (管理员)')
        self.stdout.write('  登录账号: elder_li / pass123 (老年用户)')
        self.stdout.write('  登录账号: librarian / pass123 (馆员)')
        self.stdout.write('  登录账号: reader_xiao / pass123 (普通读者)')

    def _create_users(self):
        from apps.user.models import User
        users_data = [
            ('admin', 'admin123', None, 'super_admin', True, True),
            ('elder_li', 'pass123', date(1960, 5, 15), 'reader', False, False),
            ('elder_wang', 'pass123', date(1952, 3, 20), 'reader', False, False),
            ('elder_zhang', 'pass123', date(1940, 8, 1), 'reader', False, False),
            ('elder_chen', 'pass123', date(1958, 11, 8), 'reader', False, False),
            ('librarian', 'pass123', date(1988, 1, 1), 'librarian', True, False),
            ('reader_xiao', 'pass123', date(1995, 6, 10), 'reader', False, False),
        ]
        for username, password, bday, role, staff, superuser in users_data:
            if not User.objects.filter(username=username).exists():
                if superuser:
                    u = User.objects.create_superuser(username=username, password=password, email=f'{username}@lib.com')
                else:
                    u = User.objects.create_user(username=username, password=password, birthday=bday, gender=random.choice(['M','F']), phone=f'138{random.randint(10000000,99999999)}')
                if role: u.role = role
                if staff: u.is_staff = True
                u.save()
        # 给老年用户加特殊标签
        for u in User.objects.filter(is_elderly=True):
            tags = random.sample(['chronic_disease','living_alone','rural'], random.randint(1,2))
            u.elderly_special_tags = json.dumps(tags, ensure_ascii=False)
            u.save()
        self.stdout.write(f'  用户: {User.objects.count()} 人 (老年 {User.objects.filter(is_elderly=True).count()})')

    def _create_books(self):
        from apps.book.models import Book, TherapyBook
        books_data = [
            ('黄帝内经养生智慧', '佚名', 'health', '中医经典，四季养生指南', 5),
            ('正念的奇迹', '一行禅师', 'psych', '正念冥想经典，缓解焦虑的良方', 3),
            ('老年人运动保健指南', '王健康', 'exercise', '适合老年人的温和运动方案大全', 3),
            ('营养与长寿的奥秘', '李营养', 'diet', '老年营养搭配与食疗方案', 4),
            ('睡眠革命：如何睡个好觉', '尼克·利特尔黑尔斯', 'health', '科学睡眠方法，改善失眠', 3),
            ('我们的老时光：温暖回忆录', '汪曾祺', 'literature', '温暖散文集，唤醒美好回忆', 2),
            ('高血压饮食调理全书', '张医生', 'diet', '针对老年高血压的饮食方案', 3),
            ('不焦虑的生活：情绪管理手册', '陈心理', 'psych', '焦虑舒缓自助指南', 2),
            ('失眠的中医调补', '刘燕池', 'health', '中医失眠调理方法大全', 2),
            ('故乡的食物：舌尖上的回忆', '文化部', 'literature', '怀旧美食散文，温暖你的心', 2),
            ('老年常见病预防手册', '周医生', 'medical', '心脑血管、骨质疏松预防', 3),
            ('糖尿病自我管理指南', '刘大夫', 'medical', '老年糖尿病日常管理', 3),
            ('太极拳入门到精通', '赵武术', 'exercise', '图文并茂太极拳教程', 4),
            ('本草纲目养生精选', '李时珍', 'health', '常用中草药图谱与用法', 2),
            ('诗词三百首：品味经典', '文学社', 'literature', '古典诗词精选，陶冶情操', 5),
            ('正念饮食：吃出健康好心情', '王营养', 'diet', '正念饮食法，改善情绪性进食', 2),
            ('老年心理学入门', '张教授', 'psych', '关注老年人心理健康', 2),
            ('音乐疗愈：用旋律治愈心灵', '赵音乐', 'psych', '音乐对老年人情绪的改善', 2),
            ('园艺疗法：与自然对话', '李园艺', 'psych', '园艺活动对身心健康的益处', 2),
            ('生命故事：如何撰写回忆录', '陈文学', 'literature', '引导老年人书写人生故事', 2),
        ]
        for title, author, cat, summary, copies in books_data:
            if not Book.objects.filter(title=title).exists():
                Book.objects.create(title=title, author=author, category=cat, summary=summary,
                    total_copies=copies, available_copies=copies, publisher='智慧健康出版社', publish_year=2024,
                    is_therapy_book=cat in ['psych','health','literature', 'medical'],
                    therapy_score=random.uniform(1,5))
        # 创建疗愈书单记录
        for b in Book.objects.filter(is_therapy_book=True):
            if not TherapyBook.objects.filter(book=b).exists():
                dims = ['anxiety_relief','sleep_improvement','nostalgia_therapy','music_healing','art_healing','reading_healing']
                TherapyBook.objects.create(book=b, primary_dimension=random.choice(dims),
                    difficulty=random.choice(['easy','medium']), has_large_print=random.choice([True,True,False]),
                    has_audio=random.choice([True,False]), therapy_guide=f'建议每次阅读{random.randint(15,40)}分钟')
        self.stdout.write(f'  图书: {Book.objects.count()} 本 (疗愈书单 {TherapyBook.objects.count()})')

    def _create_articles(self):
        from apps.health.models import HealthCategory, HealthArticle
        cats = ['养生保健','疾病预防','饮食营养','运动健身','心理健康','用药指南','养老政策']
        for i, name in enumerate(cats):
            HealthCategory.objects.get_or_create(name=name, defaults={'sort_order': i, 'is_elderly_featured': i < 4})
        titles = [
            '60岁以上老年人每日运动建议', '春季养生五要点：老年健康从春开始',
            '如何预防老年痴呆：保持大脑活跃的十个方法', '老年人用药安全指南：常见药物相互作用',
            '高血压患者饮食禁忌：这些食物要少吃', '正念冥想入门：每天十分钟放松身心',
            '改善睡眠的十个实用技巧', '怀旧疗法：用回忆治愈心灵',
            '情绪管理：老年人如何应对焦虑', '太极拳入门：老年人最佳运动方式',
            '老年人社交的重要性：告别孤独', '音乐疗愈：听音乐也能治病',
            '园艺活动与老年人身心健康', '阅读疗法：书本能治心病',
            '老年营养配餐指南：吃出健康', '骨关节保养：老年人运动注意事项',
            '冠心病日常管理：饮食与运动', '老年抑郁症的早期识别与干预',
            '中医养生：顺应四时调养身心', '养老政策解读：医保报销新规',
        ]
        admin = __import__('apps.user.models', fromlist=['User']).User.objects.filter(is_staff=True).first()
        for title in titles:
            if not HealthArticle.objects.filter(title=title).exists():
                audience = 'elderly' if random.random() < 0.7 else 'all'
                r = __import__('apps.core.therapy', fromlist=['tagger']).tagger.analyze(title)
                HealthArticle.objects.create(
                    title=title, content=f'{title}的详细内容。本文为老年读者介绍相关知识，提供实用的健康建议。' * 6,
                    summary=f'{title}——面向老年人的实用指南', category_id=random.randint(1, len(cats)),
                    author=admin, source='本站原创', target_audience=audience,
                    is_featured=audience=='elderly', is_published=True, large_font_friendly=audience=='elderly',
                    therapy_tags=json.dumps(r.get('therapy_tags',[]), ensure_ascii=False),
                    therapy_score=sum(r.get('therapy_scores',{}).values()),
                    view_count=random.randint(100,5000), like_count=random.randint(5,200),
                    published_at=timezone.now()-timedelta(days=random.randint(1,60)))
        self.stdout.write(f'  资讯: {HealthArticle.objects.count()} 篇')

    def _create_therapy(self):
        from apps.reading_therapy.models import TherapyActivity, UserActivityJoin, TherapyEvaluation
        activities = [
            ('老年读书分享会——正念阅读体验', 'reading_group', 'anxiety_relief', 20),
            ('怀旧故事分享——记忆中的味道', 'nostalgia_share', 'nostalgia_therapy', 15),
            ('心理健康讲座——焦虑舒缓技巧', 'mindful_reading', 'anxiety_relief', 25),
            ('音乐疗愈体验——用旋律抚慰心灵', 'music_healing', 'music_healing', 20),
            ('园艺疗愈工作坊——与植物对话', 'art_healing', 'art_healing', 15),
            ('生命回顾写作营——写下你的故事', 'life_review', 'nostalgia_therapy', 12),
        ]
        admin = __import__('apps.user.models', fromlist=['User']).User.objects.filter(is_staff=True).first()
        for i, (title, atype, dim, max_p) in enumerate(activities):
            if not TherapyActivity.objects.filter(title=title).exists():
                TherapyActivity.objects.create(
                    title=title, activity_type=atype, therapy_dimension=dim,
                    description=f'{title}：面向老年读者开展阅读疗法活动。本次活动旨在通过专业的引导，帮助参与者缓解情绪压力、改善生活质量。' * 2,
                    location=f'图书馆{i%3+1}楼活动室', max_participants=max_p,
                    current_participants=0, start_time=timezone.now()+timedelta(days=i*5+3),
                    end_time=timezone.now()+timedelta(days=i*5+3, hours=2),
                    host=admin, status=random.choice(['published','published','ongoing']))
        # 模拟报名和评测
        users = list(__import__('apps.user.models', fromlist=['User']).User.objects.filter(is_elderly=True))
        for act in TherapyActivity.objects.all():
            for user in random.sample(users, min(len(users), random.randint(2,4))):
                if not UserActivityJoin.objects.filter(user=user, activity=act).exists():
                    status = random.choice(['attended','attended','attended','registered'])
                    join = UserActivityJoin.objects.create(user=user, activity=act, join_status=status,
                        pre_mood_score=round(random.uniform(3,6.5),1) if status=='attended' else None,
                        post_mood_score=round(random.uniform(5,8.5),1) if status=='attended' else None)
                    if status == 'attended':
                        for days_ago, timing in [(random.randint(1,14),'post_test'),(random.randint(15,25),'week1_follow')]:
                            TherapyEvaluation.objects.create(user=user, activity_join=join, eval_timing=timing,
                                anxiety_score=round(random.uniform(2.5,6),1),
                                sleep_quality_score=round(random.uniform(4,8),1),
                                loneliness_score=round(random.uniform(2,6),1),
                                life_satisfaction_score=round(random.uniform(5,9),1),
                                social_engagement_score=round(random.uniform(4,8),1),
                                overall_improvement=round(random.uniform(10,55),1),
                                created_at=timezone.now()-timedelta(days=days_ago))
            act.current_participants = act.participants.count()
            act.save(update_fields=['current_participants'])
        self.stdout.write(f'  活动: {TherapyActivity.objects.count()} 个 (参与 {UserActivityJoin.objects.count()} 人次, 评测 {TherapyEvaluation.objects.count()} 条)')
