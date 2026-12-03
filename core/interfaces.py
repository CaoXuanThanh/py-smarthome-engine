from abc import ABC, abstractmethod


class ISmartDevice(ABC):
    @abstractmethod
    def turn_on(self):
        raise NotImplementedError

    @abstractmethod
    def turn_off(self):
        raise NotImplementedError

    @abstractmethod
    def set_level(self, val):
        raise NotImplementedError

    @abstractmethod
    def get_status(self):
        raise NotImplementedError
