"""
定时自动爬虫 — 每天自动抓取健康资讯
用法: python manage.py auto_crawl    (用于crontab/Windows计划任务)
"""
from django.core.management.base import BaseCommand
from apps.health.crawler import run_crawler
from apps.health.models import HealthArticle


class Command(BaseCommand):
    help = '自动爬取健康资讯（每日定时运行），文章少于30篇时补充抓取'

    def handle(self, *args, **options):
        current = HealthArticle.objects.filter(is_published=True).count()
        need = max(0, 30 - current)
        if need == 0:
            self.stdout.write(f'[AUTO-CRAWL] 已有{current}篇文章，无需抓取')
            return

        max_fetch = min(need, 15)
        self.stdout.write(f'[AUTO-CRAWL] 当前{current}篇，需补充{need}篇，本次抓取{max_fetch}篇')
        result = run_crawler(source='all', max_articles=max_fetch)
        self.stdout.write(
            self.style.SUCCESS(
                f'[AUTO-CRAWL] 完成: 新增{result["saved"]}篇, 跳过{result["skipped"]}篇, 总计{HealthArticle.objects.count()}篇'
            )
        )
