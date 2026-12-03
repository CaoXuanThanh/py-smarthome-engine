from core.commands import MacroCommand, SetLevelCommand, TurnOffCommand, TurnOnCommand
from core.devices import SmartCurtain, SmartFan, SmartLight
from core.hub import RemoteControl
from core.proxy import SmartDeviceProxy
from utils.logger import AuditLogger


def _make_control(devices, role, logger):
    proxies = {
        name: SmartDeviceProxy(device, role, logger)
        for name, device in devices.items()
    }
    return RemoteControl(), proxies


def _sleep_scene(proxies):
    return MacroCommand(
        [
            TurnOffCommand(proxies["Light"]),
            TurnOffCommand(proxies["Fan"]),
            SetLevelCommand(proxies["Curtain"], 0),
        ],
        name="Sleep Mode",
    )


def main():
    logger = AuditLogger()
    devices = {
        "Light": SmartLight(),
        "Fan": SmartFan(),
        "Curtain": SmartCurtain(),
    }
    role = "ADMIN"
    control, proxies = _make_control(devices, role, logger)

    while True:
        print("\nSmart Home Hub ({})".format(role))
        print("1. Switch user role")
        print("2. Control a device")
        print("3. Run Sleep Mode scene")
        print("4. Undo")
        print("5. Redo")
        print("6. View security log")
        print("0. Exit")
        choice = input("Choose an option: ").strip()

        try:
            if choice == "0":
                print("Goodbye.")
                return
            if choice == "1":
                selected = input("Role (ADMIN, GUEST, CHILD): ").strip().upper()
                if selected not in SmartDeviceProxy.ROLES:
                    print("Unknown role.")
                    continue
                role = selected
                control, proxies = _make_control(devices, role, logger)
            elif choice == "2":
                name = input("Device (Light, Fan, Curtain): ").strip().title()
                if name not in proxies:
                    print("Unknown device.")
                    continue
                action = input("Action (on, off, level, status): ").strip().lower()
                if action == "on":
                    control.execute(TurnOnCommand(proxies[name]))
                elif action == "off":
                    control.execute(TurnOffCommand(proxies[name]))
                elif action == "level":
                    level = int(input("New level: ").strip())
                    control.execute(SetLevelCommand(proxies[name], level))
                elif action == "status":
                    print(proxies[name].get_status())
                else:
                    print("Unknown action.")
            elif choice == "3":
                control.execute_scene(_sleep_scene(proxies), proxies["Light"])
            elif choice == "4":
                print("Undone." if control.undo() else "Nothing to undo.")
            elif choice == "5":
                print("Redone." if control.redo() else "Nothing to redo.")
            elif choice == "6":
                print(logger.read_logs() or "No audit events recorded.")
            else:
                print("Unknown option.")
        except (PermissionError, ValueError, RuntimeError) as error:
            print("Error: {}".format(error))


if __name__ == "__main__":
    main()
