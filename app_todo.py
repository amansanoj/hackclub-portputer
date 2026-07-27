import json
import ui

NAME = "To-Do List"

TODO_FILE = "todo_state.json"
REWARD_HAPPINESS_PER_TASK = 5
MAX_TASK_LEN = 30

MODE_BROWSE = "browse"
MODE_ADD = "add"


def _load_tasks():
    try:
        with open(TODO_FILE, "r") as f:
            data = json.load(f)
            return data.get("tasks", [])
    except (OSError, ValueError):
        return []


def _save_tasks(tasks):
    try:
        with open(TODO_FILE, "w") as f:
            json.dump({"tasks": tasks}, f)
    except OSError:
        pass


def run(display, keyboard, pet_state):
    tasks = _load_tasks()
    selected_index = 0
    mode = MODE_BROWSE
    draft = ""

    _draw(display, tasks, selected_index, mode, draft)

    while True:
        _update_safe()

        if keyboard.isChange() and keyboard.isPressed():
            chars = _chars(keyboard.getKeyState())

            if mode == MODE_BROWSE:
                if _hit(chars, ["`", "esc", "escape"]):
                    _save_tasks(tasks)
                    return

                elif _hit(chars, [";", "w"]) and tasks:
                    selected_index = (selected_index - 1) % len(tasks)

                elif _hit(chars, [".", "s"]) and tasks:
                    selected_index = (selected_index + 1) % len(tasks)

                elif _hit(chars, ["\r", "\n", "enter"]) and tasks:
                    task = tasks[selected_index]
                    was_done = task["done"]
                    task["done"] = not task["done"]
                    if task["done"] and not was_done:
                        pet_state.adjust_happiness(REWARD_HAPPINESS_PER_TASK)
                        pet_state.save()
                    _save_tasks(tasks)

                elif _hit(chars, ["\x08", "backspace", "bksp", "delete"]) and tasks:
                    del tasks[selected_index]
                    if selected_index >= len(tasks) and selected_index > 0:
                        selected_index -= 1
                    _save_tasks(tasks)

                elif _hit(chars, ["n"]):
                    mode = MODE_ADD
                    draft = ""

            elif mode == MODE_ADD:
                if _hit(chars, ["`", "esc", "escape"]):
                    mode = MODE_BROWSE
                    draft = ""

                elif _hit(chars, ["\r", "\n", "enter"]):
                    if draft.strip():
                        tasks.append({"text": draft.strip(), "done": False})
                        _save_tasks(tasks)
                        selected_index = len(tasks) - 1
                    mode = MODE_BROWSE
                    draft = ""

                elif _hit(chars, ["\x08", "backspace", "bksp"]):
                    draft = draft[:-1]

                else:
                    for c in chars:
                        if len(c) == 1 and len(draft) < MAX_TASK_LEN:
                            draft += c
                            break

            _draw(display, tasks, selected_index, mode, draft)


def _draw(display, tasks, selected_index, mode, draft):
    ui.clear(display)
    ui.draw_header(display, NAME)

    if mode == MODE_ADD:
        display.setTextSize(1)
        display.setTextColor(0xFFFFFF, 0x000000)
        display.setCursor(6, 20)
        display.print("New task:")
        display.setTextSize(1)
        display.setTextColor(0x00CED1, 0x000000)
        display.setCursor(6, 34)
        display.print(draft + "_")
        ui.draw_footer(display, "ENTER:save  ESC:cancel")
        return

    if not tasks:
        display.setTextSize(1)
        display.setTextColor(0x888888, 0x000000)
        display.setCursor(6, 30)
        display.print("No tasks yet. Press N to add one.")
        ui.draw_footer(display, "N:new  ESC:exit")
        return

    top = 20
    line_height = 14
    visible_count = 6

    start = 0
    if selected_index >= visible_count:
        start = selected_index - visible_count + 1
    end = min(start + visible_count, len(tasks))

    for row, idx in enumerate(range(start, end)):
        y = top + row * line_height
        task = tasks[idx]
        is_selected = idx == selected_index

        checkbox = "[x]" if task["done"] else "[ ]"
        label = "{} {}".format(checkbox, task["text"][:24])

        if is_selected:
            display.fillRect(0, y, ui.SCREEN_W, line_height, ui.COLOR_HIGHLIGHT_BG)
            fg, bg = ui.COLOR_HIGHLIGHT_FG, ui.COLOR_HIGHLIGHT_BG
        else:
            fg = 0x00FF00 if task["done"] else ui.COLOR_FG
            bg = ui.COLOR_BG

        display.setTextSize(1)
        display.setTextColor(fg, bg)
        display.setCursor(6, y + 3)
        display.print(label)

    done_count = sum(1 for t in tasks if t["done"])
    ui.draw_footer(
        display,
        "{}/{} done N: new ENTER: toggle DEL: remove".format(done_count, len(tasks)),
    )


def _update_safe():
    try:
        import M5

        M5.update()
    except Exception:
        pass


def _chars(key_state):
    try:
        return [k.lower() if len(k) == 1 else k for k in key_state] if key_state else []
    except TypeError:
        return []


def _hit(chars, targets):
    return any(t in chars for t in targets)
