
from database import get_db_connection, init_db
from werkzeug.security import generate_password_hash


def seed_data():
    init_db()
    conn = get_db_connection()

    users = [
        ("Test Student", "student@uni.kz", "student123", "student"),
        ("Test Teacher", "teacher@uni.kz", "teacher123", "teacher"),
        ("Test Admin", "admin@uni.kz", "admin123", "admin")
    ]

    for name, email, password, role in users:
        conn.execute("""
            INSERT OR IGNORE INTO users
            (full_name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (name, email, generate_password_hash(password), role))

    departments = [
        "Dean's Office",
        "Academic Office",
        "IT Department",
        "Accounting Department",
        "Student Affairs"
    ]

    for department in departments:
        conn.execute("""
            INSERT OR IGNORE INTO departments (name)
            VALUES (?)
        """, (department,))

    conn.commit()
    conn.close()

    print("Test data added successfully!")


if __name__ == "__main__":
    seed_data()
