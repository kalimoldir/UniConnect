
from database import get_db_connection


class PostRepository:

    def save(self, post):
        conn = get_db_connection()

        conn.execute("""
            INSERT INTO posts
            (author_id, title, content, post_type)
            VALUES (?, ?, ?, ?)
        """, (
            post.author_id,
            post.title,
            post.content,
            post.get_type()
        ))

        conn.commit()
        conn.close()

    def get_all(self):
        conn = get_db_connection()

        posts = conn.execute("""
            SELECT posts.*, users.full_name, users.role
            FROM posts
            JOIN users ON posts.author_id = users.id
            ORDER BY posts.id DESC
        """).fetchall()

        conn.close()
        return posts
