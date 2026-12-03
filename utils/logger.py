import os
from datetime import datetime


class AuditLogger:
    def __init__(self, log_file=None):
        if log_file is None:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            log_file = os.path.join(project_root, "logs", "audit.log")
        self.log_file = log_file

    def log(self, action, role, result, detail=""):
        timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
        fields = (timestamp, role, result, action, detail)
        safe_fields = [str(field).replace("\r", " ").replace("\n", " ") for field in fields]
        line = "{} | role={} | {} | action={} | {}\n".format(
            safe_fields[0],
            safe_fields[1],
            safe_fields[2],
            safe_fields[3],
            safe_fields[4],
        )
        directory = os.path.dirname(os.path.abspath(self.log_file))
        os.makedirs(directory, exist_ok=True)
        with open(self.log_file, "a", encoding="utf-8") as audit_file:
            audit_file.write(line)

    def read_logs(self):
        try:
            with open(self.log_file, "r", encoding="utf-8") as audit_file:
                return audit_file.read()
        except FileNotFoundError:
            return ""
