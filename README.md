# 智慧健康图书管理系统

## 论文依据
- 刘一鸣老年服务获得感四维理论
- 阅读疗法三段式应用路径

## 技术栈
Python3.9 / Django4.2LTS / MySQL8.0 / Bootstrap5 / jQuery / ECharts5
jieba / xlwt / requests

## 部署步骤

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 创建MySQL数据库
```sql
CREATE DATABASE health_library_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. 修改数据库配置
编辑 `config/settings.py` 中的 `DATABASES` 配置

### 4. 数据库迁移
```bash
python manage.py makemigrations user book borrow health logrecord reading_therapy
python manage.py migrate
```

### 5. 创建超级管理员
```bash
python manage.py createsuperuser
```

### 6. 启动服务
```bash
python manage.py runserver 0.0.0.0:8000
```

### 7. 访问
- http://localhost:8000/ → 登录页
- http://localhost:8000/admin/ → Django Admin
- http://localhost:8000/api/therapy/page/ → 阅读疗法专区

## 项目结构
```
health_lib/
  config/          settings.py, urls.py, wsgi.py
  apps/
    user/           用户模块（自定义User + 老年分层）
    book/           图书模块（疗愈书单）
    borrow/         借阅模块（事务锁 + 罚金）
    health/         健康资讯（爬虫 + jieba疗愈）
    logrecord/      行为日志（ECharts + 导出）
    reading_therapy/阅读疗法（活动 + 评测 + 推荐）
    core/           jieba疗愈标签引擎
  templates/        常规模板
  templatesold/     老年适老化模板
  manage.py
```

## 核心命令
```bash
# 刷新老年分层
python manage.py shell -c "from apps.user.models import User; [u.refresh_elderly_status() for u in User.objects.all()]"

# 健康资讯爬虫
python manage.py crawl_health --source people --max 20

# 阅读疗法爬虫
python manage.py crawl_therapy --max 15

# 图书爬虫
python manage.py crawl_books --source dangdang --max 20

# jieba疗愈标签重分析
curl -X POST http://localhost:8000/api/health/admin/reanalyze-therapy/ -u admin:password

# 批量标记逾期
curl -X POST http://localhost:8000/api/borrows/overdue-check/ -u admin:password
```
