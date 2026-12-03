from core.interfaces import ISmartDevice


class _LevelDevice(ISmartDevice):
    device_type = "Device"
    level_name = "level"
    minimum = 0
    maximum = 100
    default_level = 0

    def __init__(self, name=None):
        self.name = name or self.device_type
        self._level = self.default_level
        self._is_on = False

    def turn_on(self):
        self._is_on = True

    def turn_off(self):
        self._is_on = False

    def set_level(self, val):
        if type(val) is not int or not self.minimum <= val <= self.maximum:
            raise ValueError(
                "{} must be an integer from {} to {}".format(
                    self.level_name, self.minimum, self.maximum
                )
            )
        self._level = val

    def get_status(self):
        return {
            "name": self.name,
            "type": self.device_type,
            "is_on": self._is_on,
            "level": self._level,
            self.level_name: self._level,
        }


class SmartLight(_LevelDevice):
    device_type = "Light"
    level_name = "brightness"


class SmartFan(_LevelDevice):
    device_type = "Fan"
    level_name = "speed"
    minimum = 1
    maximum = 3
    default_level = 1


class SmartCurtain(_LevelDevice):
    device_type = "Curtain"
    level_name = "open_percentage"
