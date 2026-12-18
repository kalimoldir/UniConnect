from abc import ABC, abstractmethod
from database import get_db_connection


class Observer(ABC):

    @abstractmethod
    def update(self, user_id, message):
        pass


class NotificationObserver(Observer):

    def update(self, user_id, message):
        conn = get_db_connection()

        conn.execute("""
            INSERT INTO notifications (user_id, message)
            VALUES (?, ?)
        """, (user_id, message))

        conn.commit()
        conn.close()


class CommentSubject:

    def __init__(self):
        self.observers = []

    def attach(self, observer):
        self.observers.append(observer)

    def detach(self, observer):
        self.observers.remove(observer)

    def notify(self, user_id, message):
        for observer in self.observers:
            observer.update(user_id, message)
