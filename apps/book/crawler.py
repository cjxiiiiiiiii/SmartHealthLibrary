"""
图书爬虫 — 从豆瓣读书、当当网抓取健康/老年相关图书
用法: python manage.py crawl_books [--source douban|dangdang|all] [--max 20]
"""
import time, random, logging, re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from django.utils import timezone

from .models import Book

logger = logging.getLogger('browse')

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9',
}
session = requests.Session()
session.headers.update(HEADERS)

# ====================== 豆瓣读书 ======================

DOUBAN_TAGS = [
    ('健康', 'health'),
    ('中医', 'health'),
    ('养生', 'health'),
    ('饮食', 'diet'),
    ('运动', 'exercise'),
    ('心理学', 'psych'),
    ('老年', 'health'),
]

DOUBAN_BASE = 'https://book.douban.com'


def crawl_douban(max_books=15) -> list[dict]:
    """从豆瓣读书标签页抓取图书"""
    books = []
    for tag, category in DOUBAN_TAGS:
        if len(books) >= max_books:
            break
        url = f'{DOUBAN_BASE}/tag/{tag}?start=0&type=T'
        resp = session.get(url, timeout=15)
        if resp.status_code != 200:
            continue
        soup = BeautifulSoup(resp.text, 'lxml')
        items = soup.select('.subject-item')

        for item in items:
            if len(books) >= max_books:
                break
            try:
                book = _parse_douban_item(item, category, tag)
                if book:
                    books.append(book)
            except Exception:
                continue
        time.sleep(random.uniform(1.0, 2.0))

    return books


def _parse_douban_item(item, category, tag):
    """解析豆瓣图书列表项"""
    title_tag = item.select_one('h2 a')
    if not title_tag:
        return None
    title = title_tag.get_text(strip=True)
    url = title_tag.get('href', '')

    pub_info = item.select_one('.pub')
    pub_text = pub_info.get_text(strip=True) if pub_info else ''

    # 解析 pub 信息: "作者 / 译者 / 出版社 / 出版日期 / 价格"
    parts = [p.strip() for p in pub_text.split('/')]

    author = parts[0] if len(parts) > 0 else ''
    publisher = parts[-3].strip() if len(parts) >= 4 else (parts[-2].strip() if len(parts) >= 3 else '')
    pub_year_str = parts[-2].strip() if len(parts) >= 4 else ''
    pub_year = None
    try:
        pub_year = int(re.search(r'(\d{4})', pub_year_str).group(1))
    except (ValueError, AttributeError):
        pass

    # 评价信息
    rating_tag = item.select_one('.rating_nums')
    rating = rating_tag.get_text(strip=True) if rating_tag else ''

    # 简介（从详情页获取效率太低，留空）
    summary = f'豆瓣评分: {rating}' if rating else ''

    # 去重用豆瓣subject ID
    subject_id = None
    try:
        subject_id = re.search(r'/subject/(\d+)/', url).group(1)
    except AttributeError:
        pass

    return {
        'title': title,
        'author': author[:100],
        'publisher': publisher[:100],
        'publish_year': pub_year,
        'category': category,
        'summary': summary[:500],
        'source_url': url,
        'source': '豆瓣读书',
        'source_id': subject_id,
    }


# ====================== 当当网 ======================

DANGDANG_SEARCHES = [
    ('老年健康', 'health'),
    ('中医养生', 'health'),
    ('高血压饮食', 'diet'),
    ('糖尿病饮食', 'diet'),
    ('老年人运动', 'exercise'),
    ('老年心理', 'psych'),
]


def crawl_dangdang(max_books=15) -> list[dict]:
    """从当当网搜索图书"""
    books = []
    for keyword, category in DANGDANG_SEARCHES:
        if len(books) >= max_books:
            break
        url = f'http://search.dangdang.com/?key={keyword}&act=input'
        resp = session.get(url, timeout=15)
        if resp.status_code != 200:
            continue
        soup = BeautifulSoup(resp.text, 'lxml')
        items = soup.select('ul.bigimg li')

        for item in items:
            if len(books) >= max_books:
                break
            try:
                book = _parse_dangdang_item(item, category, keyword)
                if book:
                    books.append(book)
            except Exception:
                continue
        time.sleep(random.uniform(1.0, 2.0))

    return books


def _parse_dangdang_item(item, category, keyword):
    """解析当当网图书列表项"""
    title_tag = item.select_one('.name a') or item.select_one('a.pic')
    if not title_tag:
        return None

    raw_title = title_tag.get('title', '') or title_tag.get_text(strip=True)
    if not raw_title or len(raw_title) < 3:
        return None

    # 当当网把作者/出版社/ISBN混在标题里，需要拆分
    title, author, publisher, isbn = _clean_dangdang_title(raw_title)

    # 链接
    url = title_tag.get('href', '')
    if url.startswith('//'):
        url = 'https:' + url

    # 摘要从 .detail 获取
    detail_div = item.select_one('.detail')
    summary = detail_div.get_text(strip=True)[:500] if detail_div else ''

    # 价格
    price_tag = item.select_one('.search_now_price') or item.select_one('.price_n')
    price = price_tag.get_text(strip=True) if price_tag else ''
    if price:
        summary = f'当当价: {price}. ' + summary

    # 尝试从详情文本中提取出版年份
    pub_year = None
    if detail_div:
        try:
            pub_year = int(re.search(r'(\d{4})', detail_div.get_text()).group(1))
        except (ValueError, AttributeError):
            pass

    return {
        'title': title[:200],
        'author': author[:100],
        'publisher': publisher[:100],
        'publish_year': pub_year,
        'category': category,
        'summary': summary[:500],
        'source_url': url,
        'source': '当当网',
        'source_id': isbn,
    }


def _clean_dangdang_title(raw):
    """从当当网混合标题中提取书名、作者、出版社"""
    # 去除ISBN
    isbn_match = re.search(r'(978|979)\d{10}', raw)
    isbn = isbn_match.group(0) if isbn_match else ''
    raw = re.sub(r'(978|979)\d{10}', '', raw)

    # 去除各种广告/标签
    raw = re.sub(r'【.*?】', '', raw)
    raw = re.sub(r'[\(（](?:正版|新华|发票|无理由|速发|优质|下单|秒杀|欢迎|全国|多仓|物流|电子|保证|单本|一套).*?[\)）]', '', raw)
    raw = re.sub(r'此书.{0,15}$', '', raw)
    raw = re.sub(r'\s+', ' ', raw).strip()

    # 尝试拆分：书名 作者 出版社
    # 常见模式：书名 作者姓名+编/著/主编 出版社名
    author = ''
    publisher = ''
    title = raw

    # 匹配 "作者名 编" 或 "作者名 著" 或 "主编" 模式
    author_match = re.search(r'\s+([一-鿿]{2,4}(?:\s*[,，、]\s*[一-鿿]{2,4})*\s*(?:编|著|主编|编著|编写))', raw)
    if author_match:
        author_part = author_match.group(1)
        author = re.sub(r'\s', '', author_part)
        split_pos = author_match.start()
        title = raw[:split_pos].strip()
        rest = raw[author_match.end():].strip()
        # 出版社通常在后面
        pub_match = re.search(r'^([一-鿿]{2,}(?:出版社|书局|书店|公司|集团))', rest)
        if pub_match:
            publisher = pub_match.group(1)
            rest = rest[pub_match.end():].strip()
        if rest:
            title += ' ' + rest
    else:
        # 降级：找出版社关键词
        pub_match = re.search(r'([一-鿿]{2,}(?:出版社|书局|书店))', raw)
        if pub_match:
            publisher = pub_match.group(1)
            title = (raw[:pub_match.start()] + ' ' + raw[pub_match.end():]).strip()

    # 清理残留
    title = re.sub(r'\s+', ' ', title).strip()[:200]

    return title, author, publisher, isbn


# ====================== 主入口 ======================

def run_book_crawler(source='all', max_books=20):
    """执行图书爬虫，存入数据库"""
    all_books = []

    if source in ('all', 'douban'):
        logger.info('[book-crawler] 开始爬取豆瓣读书...')
        try:
            result = crawl_douban(max_books=max_books // 2 + 5)
            all_books.extend(result)
            logger.info(f'[book-crawler] 豆瓣获取 {len(result)} 本')
        except Exception as e:
            logger.error(f'[book-crawler] 豆瓣失败: {e}')

    if source in ('all', 'dangdang'):
        logger.info('[book-crawler] 开始爬取当当网...')
        try:
            result = crawl_dangdang(max_books=max_books // 2 + 5)
            all_books.extend(result)
            logger.info(f'[book-crawler] 当当获取 {len(result)} 本')
        except Exception as e:
            logger.error(f'[book-crawler] 当当失败: {e}')

    # 存入数据库
    saved = 0
    skipped = 0
    for b in all_books:
        # 去重（同标题不去豆瓣ID）
        exists = Book.objects.filter(title=b['title'])
        if b.get('source_id'):
            exists = exists.filter(isbn__contains=b['source_id'])
        if exists.exists():
            skipped += 1
            continue

        try:
            Book.objects.create(
                title=b['title'],
                author=b['author'],
                publisher=b.get('publisher', ''),
                publish_year=b.get('publish_year'),
                category=b.get('category', 'health'),
                summary=b.get('summary', ''),
                total_copies=random.randint(2, 5),
                available_copies=random.randint(1, 5),
                is_active=True,
            )
            saved += 1
        except Exception as e:
            t = b['title'][:30]
            logger.error(f'[book-crawler] save error: {t} - {e}')

    return {'saved': saved, 'skipped': skipped, 'total': len(all_books)}
