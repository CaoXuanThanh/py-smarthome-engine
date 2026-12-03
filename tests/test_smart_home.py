import os
import tempfile
import unittest

from core.commands import MacroCommand, SetLevelCommand, TurnOnCommand
from core.devices import SmartCurtain, SmartFan, SmartLight
from core.hub import RemoteControl
from core.proxy import SmartDeviceProxy
from utils.logger import AuditLogger


class SmartHomeTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.logger = AuditLogger(os.path.join(self.temp_dir.name, "audit.log"))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_device_level_ranges(self):
        light = SmartLight()
        fan = SmartFan()
        curtain = SmartCurtain()

        for device, level in ((light, 100), (fan, 3), (curtain, 0)):
            device.set_level(level)
            self.assertEqual(device.get_status()["level"], level)

        for device, level in ((light, 101), (fan, 0), (curtain, -1), (light, True)):
            with self.assertRaises(ValueError):
                device.set_level(level)

    def test_admin_commands_undo_and_redo_previous_level(self):
        light = SmartLight()
        proxy = SmartDeviceProxy(light, "ADMIN", self.logger)
        control = RemoteControl()
        command = SetLevelCommand(proxy, 75)

        control.execute(command)
        self.assertEqual(light.get_status()["level"], 75)
        self.assertTrue(control.undo())
        self.assertEqual(light.get_status()["level"], 0)
        self.assertTrue(control.redo())
        self.assertEqual(light.get_status()["level"], 75)

    def test_guest_can_control_light_but_not_set_level_or_curtain(self):
        light = SmartDeviceProxy(SmartLight(), "GUEST", self.logger)
        curtain = SmartDeviceProxy(SmartCurtain(), "GUEST", self.logger)
        light.turn_on()
        self.assertTrue(light.get_status()["is_on"])

        with self.assertRaises(PermissionError):
            light.set_level(50)
        with self.assertRaises(PermissionError):
            curtain.turn_on()

        log = self.logger.read_logs()
        self.assertIn("role=GUEST | ALLOWED | action=turn_on", log)
        self.assertIn("role=GUEST | DENIED | action=set_level(50)", log)
        self.assertIn("role=GUEST | DENIED | action=turn_on", log)

    def test_child_cannot_run_scenes(self):
        devices = [
            SmartDeviceProxy(SmartLight(), "CHILD", self.logger),
            SmartDeviceProxy(SmartFan(), "CHILD", self.logger),
        ]
        scene = MacroCommand([TurnOnCommand(devices[0]), TurnOnCommand(devices[1])], "Test")
        control = RemoteControl()

        with self.assertRaises(PermissionError):
            control.execute_scene(scene, devices[0])

        self.assertFalse(control.undo_stack)
        self.assertFalse(devices[0].device.get_status()["is_on"])
        self.assertIn("DENIED | action=run_scene(Test)", self.logger.read_logs())

    def test_child_can_control_only_light(self):
        light = SmartDeviceProxy(SmartLight(), "CHILD", self.logger)
        fan = SmartDeviceProxy(SmartFan(), "CHILD", self.logger)

        light.turn_on()
        self.assertTrue(light.get_status()["is_on"])
        with self.assertRaises(PermissionError):
            fan.turn_on()
        with self.assertRaises(PermissionError):
            fan.set_level(2)

    def test_macro_undo_restores_device_state(self):
        light = SmartLight()
        proxy = SmartDeviceProxy(light, "ADMIN", self.logger)
        control = RemoteControl()
        scene = MacroCommand([TurnOnCommand(proxy), SetLevelCommand(proxy, 60)], "Bright")

        control.execute(scene)
        self.assertTrue(light.get_status()["is_on"])
        self.assertEqual(light.get_status()["level"], 60)
        control.undo()
        self.assertFalse(light.get_status()["is_on"])
        self.assertEqual(light.get_status()["level"], 0)


if __name__ == "__main__":
    unittest.main()
