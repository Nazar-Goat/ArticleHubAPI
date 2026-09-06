from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from mongoengine.queryset.visitor import Q

from .models import Article
from .tasks import analyze_article
from .serializers import (
    ArticleCreateSerializer,
    ArticleUpdateSerializer,
    ArticleListSerializer,
    ArticleDetailSerializer,
    article_to_dict,
)


class ArticleListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        articles = Article.objects.all()

        search = request.query_params.get("search")
        if search:
            articles = articles.filter(Q(title__icontains=search) | Q(content__icontains=search))

        tag = request.query_params.get("tag")
        if tag:
            articles = articles.filter(tags=tag)

        data = [article_to_dict(a, detailed=False) for a in articles]
        serializer = ArticleListSerializer(data, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ArticleCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        article = Article(
            title=validated["title"],
            content=validated["content"],
            tags=validated.get("tags", []),
            author=request.user,
        )
        article.save()

        output = ArticleDetailSerializer(article_to_dict(article))
        return Response(output.data, status=status.HTTP_201_CREATED)


class ArticleDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, article_id):
        try:
            return Article.objects.get(id=article_id)
        except Article.DoesNotExist:
            return None

    def get(self, request, article_id):
        article = self.get_object(article_id)
        if article is None:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        output = ArticleDetailSerializer(article_to_dict(article))
        return Response(output.data)

    def put(self, request, article_id):
        article = self.get_object(article_id)
        if article is None:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        if article.author.id != request.user.id:
            return Response({"detail": "Only the author can edit this article"}, status=status.HTTP_403_FORBIDDEN)

        serializer = ArticleUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        validated = serializer.validated_data

        for field in ("title", "content", "tags"):
            if field in validated:
                setattr(article, field, validated[field])
        article.save()

        output = ArticleDetailSerializer(article_to_dict(article))
        return Response(output.data)

    def delete(self, request, article_id):
        article = self.get_object(article_id)
        if article is None:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        if article.author.id != request.user.id:
            return Response({"detail": "Only the author can delete this article"}, status=status.HTTP_403_FORBIDDEN)

        article.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ArticleAnalyzeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, article_id):
        try:
            article = Article.objects.get(id=article_id)
        except Article.DoesNotExist:
            return Response({"detail": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        analyze_article.delay(str(article.id))
        return Response({"detail": "Analysis started"}, status=status.HTTP_202_ACCEPTED)