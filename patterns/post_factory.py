
from abc import ABC, abstractmethod


class Post(ABC):

    def __init__(self, title, content, author_id):
        self.title = title
        self.content = content
        self.author_id = author_id

    @abstractmethod
    def get_type(self):
        pass


class NewsPost(Post):

    def get_type(self):
        return "news"


class DiscussionPost(Post):

    def get_type(self):
        return "discussion"


class PostFactory(ABC):

    @abstractmethod
    def create_post(self, title, content, author_id):
        pass


class NewsFactory(PostFactory):

    def create_post(self, title, content, author_id):
        return NewsPost(title, content, author_id)


class DiscussionFactory(PostFactory):

    def create_post(self, title, content, author_id):
        return DiscussionPost(title, content, author_id)
    
