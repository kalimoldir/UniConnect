
from database import get_db_connection


class CommentRepository:

    def save(self, post_id, author_id, content):
        conn = get_db_connection()

        conn.execute("""
            INSERT INTO comments
            (post_id, author_id, content)
            VALUES (?, ?, ?)
        """, (post_id, author_id, content))

        conn.commit()
        conn.close()

    def get_by_post(self, post_id):
        conn = get_db_connection()

        comments = conn.execute("""
            SELECT comments.*, users.full_name, users.role
            FROM comments
            JOIN users ON comments.author_id = users.id
            WHERE comments.post_id = ?
            ORDER BY comments.id ASC
        """, (post_id,)).fetchall()

        conn.close()
        return comments
