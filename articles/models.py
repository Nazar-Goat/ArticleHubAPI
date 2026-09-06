from mongoengine import Document, StringField, DateTimeField, ReferenceField, ListField, CASCADE, DictField
from datetime import datetime

from users.models import User

class Article(Document):
    title = StringField(required=True, max_length=300)
    content = StringField(required=True)
    tags = ListField(StringField(max_length=50), default=list)
    author = ReferenceField(User, required=True, reverse_delete_rule=CASCADE)
    created_at = DateTimeField(default=datetime.now)
    analysis = DictField(default=dict)

    meta = {
        'collection': 'articles',
        'indexes': ['tags', 'author'],
        'ordering': ['-created_at'],
    }
