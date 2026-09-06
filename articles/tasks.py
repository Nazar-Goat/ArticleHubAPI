from celery import shared_task


@shared_task
def analyze_article(article_id):
    from .models import Article

    try:
        article = Article.objects.get(id=article_id)
    except Article.DoesNotExist:
        return f"Article {article_id} not found"

    word_count = len(article.content.split())
    unique_tags = len(set(article.tags))

    article.analysis = {"word_count": word_count, "unique_tags": unique_tags}
    article.save()

    return f"Analyzed article {article_id}: {word_count} words, {unique_tags} unique tags"


@shared_task
def log_article_stats():
    from .models import Article

    count = Article.objects.count()
    print(f"[DAILY STATS] Total articles in DB: {count}")
    return f"Total articles: {count}"