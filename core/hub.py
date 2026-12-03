class RemoteControl:
    def __init__(self):
        self.undo_stack = []
        self.redo_stack = []

    def execute(self, command):
        command.execute()
        self.undo_stack.append(command)
        self.redo_stack.clear()

    def execute_scene(self, command, authorizer):
        authorizer.authorize_scene(command.name)
        self.execute(command)

    def undo(self):
        if not self.undo_stack:
            return False
        command = self.undo_stack[-1]
        command.undo()
        self.undo_stack.pop()
        self.redo_stack.append(command)
        return True

    def redo(self):
        if not self.redo_stack:
            return False
        command = self.redo_stack[-1]
        command.execute()
        self.redo_stack.pop()
        self.undo_stack.append(command)
        return True
