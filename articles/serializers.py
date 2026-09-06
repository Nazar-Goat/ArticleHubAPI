from rest_framework import serializers


class ArticleCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=300)
    content = serializers.CharField()
    tags = serializers.ListField(child=serializers.CharField(max_length=50), required=False, default=list)


class ArticleUpdateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=300, required=False)
    content = serializers.CharField(required=False)
    tags = serializers.ListField(child=serializers.CharField(max_length=50), required=False)


class ArticleListSerializer(serializers.Serializer):
    id = serializers.CharField()
    title = serializers.CharField()
    tags = serializers.ListField(child=serializers.CharField())
    author = serializers.CharField()


class ArticleDetailSerializer(serializers.Serializer):
    id = serializers.CharField()
    title = serializers.CharField()
    content = serializers.CharField()
    tags = serializers.ListField(child=serializers.CharField())
    author = serializers.CharField()
    created_at = serializers.DateTimeField()
    analysis = serializers.DictField(required=False)


def article_to_dict(article, detailed=True):
    base = {
        "id": str(article.id),
        "title": article.title,
        "tags": article.tags,
        "author": str(article.author.id),
    }
    if detailed:
        base["content"] = article.content
        base["created_at"] = article.created_at
        base["analysis"] = article.analysis
    return base