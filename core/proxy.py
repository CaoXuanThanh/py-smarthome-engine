from core.interfaces import ISmartDevice
from utils.logger import AuditLogger


class SmartDeviceProxy(ISmartDevice):
    ADMIN = "ADMIN"
    GUEST = "GUEST"
    CHILD = "CHILD"
    ROLES = (ADMIN, GUEST, CHILD)

    def __init__(self, device, role, logger=None):
        self.device = device
        self.role = role.upper() if isinstance(role, str) else role
        if self.role not in self.ROLES:
            raise ValueError("Unknown role: {}".format(role))
        self.logger = logger or AuditLogger()

    def _is_allowed(self, action):
        if self.role == self.ADMIN:
            return True
        device_type = self.device.device_type
        if action in ("turn_on", "turn_off", "get_status"):
            if self.role == self.GUEST:
                return device_type in ("Light", "Fan")
            return device_type == "Light"
        return False

    def _perform(self, action, callback):
        if not self._is_allowed(action):
            self.logger.log(action, self.role, "DENIED", self.device.name)
            raise PermissionError(
                "{} cannot {} {}".format(self.role, action, self.device.name)
            )
        try:
            result = callback()
        except Exception as error:
            self.logger.log(
                action, self.role, "DENIED", "{}: {}".format(self.device.name, error)
            )
            raise
        self.logger.log(action, self.role, "ALLOWED", self.device.name)
        return result

    def turn_on(self):
        return self._perform("turn_on", self.device.turn_on)

    def turn_off(self):
        return self._perform("turn_off", self.device.turn_off)

    def set_level(self, val):
        return self._perform("set_level({})".format(val), lambda: self.device.set_level(val))

    def get_status(self):
        return self._perform("get_status", self.device.get_status)

    def authorize_scene(self, scene_name):
        action = "run_scene({})".format(scene_name)
        if self.role != self.ADMIN:
            self.logger.log(action, self.role, "DENIED")
            raise PermissionError("{} cannot run scenes".format(self.role))
        self.logger.log(action, self.role, "ALLOWED")
