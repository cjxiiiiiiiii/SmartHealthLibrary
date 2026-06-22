"""
健康资讯爬虫 — 人民健康网/新华健康 + 文章配图抓取
支持: 提取正文图片 / 无图时自动生成疗愈主题配图
"""
import time, random, logging, re, os, hashlib
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from django.utils import timezone
from django.conf import settings
from apps.health.models import HealthArticle, HealthCategory

logger = logging.getLogger('behavior')
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9',
}

# 疗愈主题默认配图（无版权占位图服务）
THERAPY_IMAGES = {
    'anxiety_relief': 'https://img.zcool.cn/community/01f5e35d5a7e1aa801219c77e04df3.jpg',
    'sleep_improvement': 'https://img.zcool.cn/community/012c3d5d5a7e1aa801219c77a8e6e3.jpg',
    'nostalgia_therapy': 'https://img.zcool.cn/community/01b4a95d5a7e1aa801219c77c9b2d7.jpg',
    'default': 'https://img.zcool.cn/community/018d4d5d5a7e1aa801219c77c6e3e9.jpg',
}

# 更可靠的占位图服务
PLACEHOLDER_SERVICES = [
    lambda text: f'https://via.placeholder.com/800x400/2e7d32/ffffff?text={text[:20]}',
    lambda text: f'https://dummyimage.com/800x400/e8f5e9/2e7d32&text={text[:15]}',
]


def safe_get(url, timeout=15):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        if r.status_code == 200:
            r.encoding = r.apparent_encoding or 'utf-8'
            return r
    except Exception as e:
        logger.debug(f'safe_get error: {url[:60]} - {e}')
    return None


def extract_images(soup, base_url, max_images=3):
    """从页面提取配图URL"""
    images = []
    # 正文中的图片
    for sel in ['.article-content img', '.content img', 'article img', '.text img', '.detail-content img']:
        for img in soup.select(sel):
            src = img.get('src', '') or img.get('data-src', '')
            if src and len(src) > 10 and not any(k in src for k in ['icon','logo','qr','广告','banner']):
                full = urljoin(base_url, src)
                if full not in images:
                    images.append(full)
        if images:
            break

    # 降级：页面中任何大图
    if not images:
        for img in soup.find_all('img'):
            src = img.get('src', '') or img.get('data-src', '')
            if src and len(src) > 15 and any(src.endswith(ext) for ext in ['.jpg','.jpeg','.png','.webp']):
                images.append(urljoin(base_url, src))
            if len(images) >= max_images:
                break
    return images[:max_images]


def assign_therapy_image(title, content):
    """根据内容疗愈标签分配配图"""
    from apps.core.therapy import tagger
    result = tagger.analyze(title + ' ' + content[:500])

    # 按疗愈维度匹配
    dim_order = ['anxiety_relief', 'sleep_improvement', 'nostalgia_therapy',
                 'music_healing', 'art_healing', 'nature_healing', 'social_healing', 'reading_healing']
    for dim in dim_order:
        if dim in result.get('therapy_scores', {}) and result['therapy_scores'][dim] > 0:
            if dim in THERAPY_IMAGES:
                return THERAPY_IMAGES[dim]

    return THERAPY_IMAGES['default']


# ====================== 爬虫源：人民健康网 ======================

def crawl_people(max_articles=10):
    articles = []
    urls = [
        'http://health.people.com.cn/',
        'http://health.people.com.cn/GB/14739/index.html',
    ]
    for list_url in urls:
        if len(articles) >= max_articles:
            break
        resp = safe_get(list_url)
        if not resp:
            continue
        soup = BeautifulSoup(resp.text, 'lxml')
        links = []
        for a in soup.find_all('a', href=True):
            text = a.get_text(strip=True)
            href = a['href']
            if text and len(text) > 12 and '/n1/' in href:
                links.append((urljoin(list_url, href), text))

        seen = set()
        for url, fallback_title in [(u,t) for u,t in links if not (u in seen or seen.add(u))]:
            if len(articles) >= max_articles:
                break
            try:
                article = extract_article(url, fallback_title, '人民健康网')
                if article:
                    articles.append(article)
                time.sleep(random.uniform(0.8, 2.0))
            except Exception as e:
                logger.debug(f'extract error: {e}')

    return articles


def crawl_xinhua(max_articles=10):
    articles = []
    urls = [
        'http://www.xinhuanet.com/health/',
        'http://www.xinhuanet.com/health/jkys.htm',
    ]
    for list_url in urls:
        if len(articles) >= max_articles:
            break
        resp = safe_get(list_url)
        if not resp:
            continue
        soup = BeautifulSoup(resp.text, 'lxml')
        links = []
        for a in soup.find_all('a', href=True):
            text = a.get_text(strip=True)
            href = a['href']
            if text and len(text) > 10 and any(k in href for k in ('/2024','/2025','/2026','c_')):
                links.append((urljoin(list_url, href), text))

        seen = set()
        for url, fallback_title in [(u,t) for u,t in links if not (u in seen or seen.add(u))]:
            if len(articles) >= max_articles:
                break
            try:
                article = extract_article(url, fallback_title, '新华健康')
                if article:
                    articles.append(article)
                time.sleep(random.uniform(0.8, 2.0))
            except Exception as e:
                logger.debug(f'extract error: {e}')
    return articles


def extract_article(url, fallback_title, source_name):
    """通用文章提取器 — 包含图片抓取"""
    resp = safe_get(url)
    if not resp:
        return None

    soup = BeautifulSoup(resp.text, 'lxml')

    # 标题
    title = ''
    for sel in ['h1', '.article-title', '.title', '.text_title', 'h2']:
        tag = soup.select_one(sel)
        if tag:
            title = tag.get_text(strip=True)
            if len(title) > 4:
                break
    if not title or len(title) < 4:
        title = fallback_title

    # 正文
    content_parts = []
    for sel in ['.article-content', '.content', '.article', '.text', '.detail-content', 'article']:
        div = soup.select_one(sel)
        if div:
            for p in div.find_all(['p', 'h3']):
                text = p.get_text(strip=True)
                if text and len(text) > 15:
                    if not any(s in text for s in ['责任编辑','相关新闻','广告','分享到','延伸阅读']):
                        content_parts.append(text)
            if content_parts:
                break

    if not content_parts:
        for p in soup.find_all('p'):
            text = p.get_text(strip=True)
            if text and len(text) > 20:
                content_parts.append(text)

    content = '\n\n'.join(content_parts[:30])
    if len(content) < 80:
        return None

    # 摘要
    summary_tag = soup.select_one('.summary, .intro, .article-summary')
    summary = summary_tag.get_text(strip=True)[:400] if summary_tag else content[:150]

    # --- 抓取配图 ---
    images = extract_images(soup, url)
    cover_url = images[0] if images else assign_therapy_image(title, content)

    return {
        'title': title[:200],
        'content': content[:5000],
        'summary': summary,
        'source': source_name,
        'source_url': url,
        'cover_url': cover_url,
    }


# ====================== 主入口 ======================

def run_crawler(source='all', max_articles=20, admin_user=None):
    all_articles = []
    if source in ('all', 'people'):
        try:
            result = crawl_people(max_articles // 2 + 3)
            all_articles.extend(result)
            logger.info(f'[crawler] people: {len(result)} articles')
        except Exception as e:
            logger.error(f'[crawler] people error: {e}')

    if source in ('all', 'xinhua'):
        try:
            result = crawl_xinhua(max_articles // 2 + 3)
            all_articles.extend(result)
            logger.info(f'[crawler] xinhua: {len(result)} articles')
        except Exception as e:
            logger.error(f'[crawler] xinhua error: {e}')

    # 确保有分类
    cat, _ = HealthCategory.objects.get_or_create(
        name='养生保健',
        defaults={'sort_order': 0, 'is_elderly_featured': True}
    )

    saved = 0
    for a in all_articles:
        if HealthArticle.objects.filter(title=a['title']).exists():
            continue

        try:
            # 下载封面图到本地
            cover_image = None
            if a.get('cover_url'):
                cover_image = download_cover(a['cover_url'], a['title'])

            HealthArticle.objects.create(
                title=a['title'],
                content=a['content'],
                summary=a['summary'][:400],
                category=cat,
                source=a['source'],
                source_url=a['source_url'],
                is_published=True,
                target_audience='all',
                cover_image=cover_image or '',
                published_at=timezone.now(),
            )
            saved += 1
        except Exception as e:
            logger.error(f'[crawler] save error: {e}')

    # 为已有文章补充配图
    for article in HealthArticle.objects.filter(cover_image=''):
        url = assign_therapy_image(article.title, article.content)
        if url:
            article.cover_image = url
            article.save(update_fields=['cover_image'])

    return {'saved': saved, 'skipped': len(all_articles) - saved, 'total': len(all_articles)}


def download_cover(url, title):
    """下载封面图到本地media目录，失败则返回原URL"""
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code == 200 and len(r.content) > 1000:
            ext = url.split('.')[-1].split('?')[0]
            if ext not in ('jpg','jpeg','png','webp'):
                ext = 'jpg'
            filename = hashlib.md5(title.encode()).hexdigest()[:12] + '.' + ext
            media_dir = os.path.join(settings.MEDIA_ROOT, 'health_covers')
            os.makedirs(media_dir, exist_ok=True)
            filepath = os.path.join(media_dir, filename)
            with open(filepath, 'wb') as f:
                f.write(r.content)
            return 'health_covers/' + filename
    except Exception:
        pass
    return url  # 降级返回原URL（占位图）
