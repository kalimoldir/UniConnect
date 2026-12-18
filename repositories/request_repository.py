
from database import get_db_connection


class RequestRepository:

    def save(self, student_id, department, title,
             description, category, is_private):

        conn = get_db_connection()

        dept = conn.execute("""
            SELECT id FROM departments
            WHERE name = ?
        """, (department,)).fetchone()

        if not dept:
            conn.close()
            raise ValueError("Department not found")

        cursor = conn.execute("""
            INSERT INTO requests
            (student_id, department_id, title,
             description, category, status, is_private)
            VALUES (?, ?, ?, ?, ?, 'submitted', ?)
        """, (
            student_id,
            dept["id"],
            title,
            description,
            category,
            is_private
        ))

        request_id = cursor.lastrowid

        conn.execute("""
            INSERT INTO request_history
            (request_id, changed_by, new_status)
            VALUES (?, ?, 'submitted')
        """, (request_id, student_id))

        conn.commit()
        conn.close()

    
    def get_visible(self, user_id, role):
        conn = get_db_connection()

        items = conn.execute("""
            SELECT requests.*, users.full_name,
                   departments.name AS department_name
            FROM requests
            JOIN users ON requests.student_id = users.id
            JOIN departments
                ON requests.department_id = departments.id
            WHERE requests.is_private = 0
               OR requests.student_id = ?
               OR ? = 'admin'
            ORDER BY requests.id DESC
        """, (user_id, role)).fetchall()

        conn.close()
        return items


    def get_by_id(self, request_id):
        conn = get_db_connection()

        item = conn.execute("""
            SELECT * FROM requests
            WHERE id = ?
        """, (request_id,)).fetchone()

        conn.close()
        return item

    def update_status(self, request_id, admin_id,
                      old_status, new_status, message):

        conn = get_db_connection()

        try:
            cursor = conn.execute("""
                UPDATE requests
                SET status = ?
                WHERE id = ? AND status = ?
            """, (new_status, request_id, old_status))

            if cursor.rowcount != 1:
                conn.rollback()
                return False

            conn.execute("""
                INSERT INTO request_history
                (request_id, changed_by, old_status,
                 new_status, message)
                VALUES (?, ?, ?, ?, ?)
            """, (
                request_id,
                admin_id,
                old_status,
                new_status,
                message
            ))

            conn.commit()
            return True

        finally:
            conn.close()


        conn.close()
        return items

    def get_history(self, request_id):
        conn = get_db_connection()

        history = conn.execute("""
            SELECT request_history.*, users.full_name
            FROM request_history
            JOIN users
                ON request_history.changed_by = users.id
            WHERE request_history.request_id = ?
            ORDER BY request_history.id ASC
        """, (request_id,)).fetchall()

        conn.close()
        return history
