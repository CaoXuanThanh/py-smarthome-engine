from abc import ABC, abstractmethod


class ICommand(ABC):
    @abstractmethod
    def execute(self):
        raise NotImplementedError

    @abstractmethod
    def undo(self):
        raise NotImplementedError


class TurnOnCommand(ICommand):
    def __init__(self, device):
        self.device = device
        self._previous_is_on = None

    def execute(self):
        self._previous_is_on = self.device.get_status()["is_on"]
        self.device.turn_on()

    def undo(self):
        if self._previous_is_on is None:
            raise RuntimeError("Cannot undo a command that has not been executed")
        (self.device.turn_on if self._previous_is_on else self.device.turn_off)()


class TurnOffCommand(ICommand):
    def __init__(self, device):
        self.device = device
        self._previous_is_on = None

    def execute(self):
        self._previous_is_on = self.device.get_status()["is_on"]
        self.device.turn_off()

    def undo(self):
        if self._previous_is_on is None:
            raise RuntimeError("Cannot undo a command that has not been executed")
        (self.device.turn_on if self._previous_is_on else self.device.turn_off)()


class SetLevelCommand(ICommand):
    def __init__(self, device, val):
        self.device = device
        self.val = val
        self._previous_status = None

    def execute(self):
        self._previous_status = self.device.get_status()
        self.device.set_level(self.val)

    def undo(self):
        if self._previous_status is None:
            raise RuntimeError("Cannot undo a command that has not been executed")
        self.device.set_level(self._previous_status["level"])
        if self._previous_status["is_on"]:
            self.device.turn_on()
        else:
            self.device.turn_off()


class MacroCommand(ICommand):
    def __init__(self, commands, name="Scene"):
        self.commands = list(commands)
        self.name = name

    def execute(self):
        completed = []
        try:
            for command in self.commands:
                command.execute()
                completed.append(command)
        except Exception:
            for command in reversed(completed):
                try:
                    command.undo()
                except Exception:
                    pass
            raise

    def undo(self):
        for command in reversed(self.commands):
            command.undo()
