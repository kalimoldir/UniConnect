from abc import ABC, abstractmethod


class RoutingStrategy(ABC):

    @abstractmethod
    def get_department(self):
        pass


class ScheduleStrategy(RoutingStrategy):

    def get_department(self):
        return "Academic Office"


class EducationStrategy(RoutingStrategy):

    def get_department(self):
        return "Dean's Office"


class TechnicalStrategy(RoutingStrategy):

    def get_department(self):
        return "IT Department"


class RequestRouter:

    def __init__(self, strategy):
        self.strategy = strategy

    def route(self):
        return self.strategy.get_department()
    

class PaymentStrategy(RoutingStrategy):

    def get_department(self):
        return "Accounting Department"


class OtherStrategy(RoutingStrategy):
 
    def get_department(self):
        return "Student Affairs"
