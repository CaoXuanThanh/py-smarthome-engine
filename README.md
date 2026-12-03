# Smart Home Hub

A standard-library Python console app demonstrating smart devices, commands and
scenes, role-based access control, and an append-only audit log.

Run from the project directory:

```sh
python main.py
```

The default user is `ADMIN`. Use the menu to switch to `GUEST` or `CHILD`,
control devices, run the Sleep Mode scene, undo or redo commands, and view
`logs/audit.log`. Guests can control Lights and Fans; children can control
Lights only. Only administrators can change device levels or run scenes.

Run the tests with:

```sh
python -m unittest discover -s tests
```