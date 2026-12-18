from abc import ABC, abstractmethod


class RequestAccess(ABC):

    @abstractmethod
    def get_by_id(self, request_id):
        pass


class RealRequestAccess(RequestAccess):

    def __init__(self, repository):
        self.repository = repository

    def get_by_id(self, request_id):
        return self.repository.get_by_id(request_id)


class ProtectionProxy(RequestAccess):

    def __init__(self, real_access, user_id, role):
        self.real_access = real_access
        self.user_id = user_id
        self.role = role

    def get_by_id(self, request_id):
        item = self.real_access.get_by_id(request_id)

        if item is None:
            return None

        if (
            self.role == "admin"
            or item["student_id"] == self.user_id
            or item["is_private"] == 0
        ):
            return item

        raise PermissionError("Access denied")
