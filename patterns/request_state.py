from abc import ABC, abstractmethod


class RequestState(ABC):

    @abstractmethod
    def allowed_transitions(self):
        pass


class SubmittedState(RequestState):

    def allowed_transitions(self):
        return ["in_progress", "rejected"]


class InProgressState(RequestState):

    def allowed_transitions(self):
        return ["resolved", "rejected"]


class RequestContext:

    def __init__(self, status):
        states = {
            "submitted": SubmittedState(),
            "in_progress": InProgressState(),
            "resolved": ResolvedState(),
            "rejected": RejectedState()
        }

        self.state = states[status]

    def can_change(self, new_status):
        return new_status in self.state.allowed_transitions()


class ResolvedState(RequestState):

    def allowed_transitions(self):
        return []


class RejectedState(RequestState):

    def allowed_transitions(self):
        return []