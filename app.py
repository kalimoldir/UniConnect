
from flask import Flask

app = Flask(__name__)

    
import secrets
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from database import get_db_connection
from translations import TRANSLATIONS
from patterns.post_factory import NewsFactory, DiscussionFactory
from repositories.post_repository import PostRepository
from flask import abort
from patterns.observer import CommentSubject, NotificationObserver
from repositories.comment_repository import CommentRepository

from repositories.request_repository import RequestRepository

from patterns.routing_strategy import (
    RequestRouter,
    ScheduleStrategy,
    EducationStrategy,
    TechnicalStrategy,
    PaymentStrategy,
    OtherStrategy
)
from patterns.request_state import RequestContext
from patterns.request_proxy import (
    RealRequestAccess,
    ProtectionProxy
)

app = Flask(__name__)
post_repository = PostRepository()
request_repository = RequestRepository()
comment_repository = CommentRepository()

comment_subject = CommentSubject()
comment_subject.attach(NotificationObserver())
app.secret_key = secrets.token_hex(32)

@app.context_processor
def inject_translations():
    lang = session.get("lang", "en")
    return {
        "t": TRANSLATIONS.get(lang, TRANSLATIONS["en"]),
        "lang": lang
    }


@app.route("/language/<lang>")
def change_language(lang):
    if lang in TRANSLATIONS:
        session["lang"] = lang

    if "user_id" in session:
        return redirect(url_for("home"))

    return redirect(url_for("login"))


@app.route("/comment/<int:post_id>", methods=["POST"])
def add_comment(post_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    content = request.form.get("content", "").strip()

    if not content or len(content) > 2000:
        abort(400)

    conn = get_db_connection()

    post = conn.execute(
        "SELECT * FROM posts WHERE id = ?",
        (post_id,)
    ).fetchone()

    conn.close()

    if not post:
        abort(404)

    comment_repository.save(
        post_id,
        session["user_id"],
        content
    )

    if post["author_id"] != session["user_id"]:
        comment_subject.notify(
            post["author_id"],
            f'{session["full_name"]}: {post["title"]}'
        )

    return redirect(url_for("home"))





@app.route("/")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))

    post_type = request.args.get("type")
    posts = post_repository.get_all()

    if post_type in ("news", "discussion"):
        posts = [
            post for post in posts
            if post["post_type"] == post_type
        ]

    comments = {
        post["id"]: comment_repository.get_by_post(post["id"])
        for post in posts
    }

    return render_template(
        "index.html",
        posts=posts,
        comments=comments,
        post_type=post_type
    )



@app.route("/create-post", methods=["POST"])
def create_post():
    if "user_id" not in session:
        return redirect(url_for("login"))

    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    post_type = request.form.get("post_type")

    if not title or not content:
        abort(400)

    if post_type == "news":
        if session["role"] not in ("teacher", "admin"):
            abort(403)

        factory = NewsFactory()

    elif post_type == "discussion":
        factory = DiscussionFactory()

    else:
        abort(400)

    post = factory.create_post(
        title,
        content,
        session["user_id"]
    )

    post_repository.save(post)

    return redirect(url_for("home"))



@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(
            user["password_hash"], password
        ):
            selected_lang = session.get("lang", "en")
            session.clear()
            session["lang"] = selected_lang
            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]
            session["role"] = user["role"]

            return redirect(url_for("home"))

        error = "Invalid email or password"

    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    selected_lang = session.get("lang", "en")
    session.clear()
    session["lang"] = selected_lang
    return redirect(url_for("login"))


@app.route("/notifications")
def notifications():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    items = conn.execute("""
        SELECT * FROM notifications
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    conn.close()

    return render_template(
        "notifications.html",
        notifications=items
    )


@app.route("/notifications/read", methods=["POST"])
def read_notifications():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    conn.execute("""
        UPDATE notifications
        SET is_read = 1
        WHERE user_id = ?
    """, (session["user_id"],))

    conn.commit()
    conn.close()

    return redirect(url_for("notifications"))


@app.route("/requests")
def student_requests():
    if "user_id" not in session:
        return redirect(url_for("login"))

    items = request_repository.get_visible(
        session["user_id"],
        session["role"]
    )

    return render_template("requests.html", items=items)


@app.route("/create-request", methods=["POST"])
def create_request():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "student":
        abort(403)

    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    category = request.form.get("category")

    is_private = 0 if request.form.get("public") else 1

    if not title or not description:
        abort(400)

    if len(title) > 200 or len(description) > 5000:
        abort(400)

    strategies = {
        "schedule": ScheduleStrategy(),
        "education": EducationStrategy(),
        "technical": TechnicalStrategy(),
        "payment": PaymentStrategy(),
        "other": OtherStrategy()
    }

    if category not in strategies:
        abort(400)

    router = RequestRouter(strategies[category])
    department = router.route()

    request_repository.save(
        session["user_id"],
        department,
        title,
        description,
        category,
        is_private
    )

    return redirect(url_for("student_requests"))

@app.route("/request/<int:request_id>/status",
           methods=["POST"])
def update_request_status(request_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "admin":
        abort(403)

    item = request_repository.get_by_id(request_id)

    if not item:
        abort(404)

    new_status = request.form.get("status")
    message = request.form.get("message", "").strip()

    if not message or len(message) > 2000:
        abort(400)

    context = RequestContext(item["status"])

    if not context.can_change(new_status):
        abort(400)

    updated = request_repository.update_status(
        request_id,
        session["user_id"],
        item["status"],
        new_status,
        message
    )

    if not updated:
        abort(409)

    comment_subject.notify(
        item["student_id"],
        f'#{request_id}: {item["title"]} — {message}'
    )

    return redirect(url_for("student_requests"))


@app.route("/request/<int:request_id>")
def request_details(request_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    proxy = ProtectionProxy(
        RealRequestAccess(request_repository),
        session["user_id"],
        session["role"]
    )

    try:
        item = proxy.get_by_id(request_id)
    except PermissionError:
        abort(403)

    if item is None:
        abort(404)

    history = request_repository.get_history(request_id)

    return render_template(
        "request_details.html",
        item=item,
        history=history
    )


@app.route("/my-requests")
def my_requests():

    if "user_id" not in session:
        return redirect(url_for("login"))

    items = request_repository.get_visible(
        session["user_id"],
        session["role"]
    )

    items = [
        item for item in items
        if item["student_id"] == session["user_id"]
    ]

    return render_template(
        "requests.html",
        items=items,
        my_only=True
    )


if __name__ == "__main__":
    app.run(debug=True)


if __name__ == "__main__":
    app.run(debug=True)
