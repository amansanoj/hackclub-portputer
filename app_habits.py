import json
import ui

NAME = "Habits"

HABITS_FILE = "habits_state.json"
REWARD_HAPPINESS_PER_CHECK = 4
REWARD_ENERGY_PER_CHECK = 2
MAX_NAME_LEN = 20

MODE_BROWSE = "browse"
MODE_ADD = "add"


def _load():
    try:
        with open(HABITS_FILE, "r") as f:
            data = json.load(f)
            return data.get("habits", []), data.get("day", 0)
    except (OSError, ValueError):
        return [], 0


def _save(habits, day):
    try:
        with open(HABITS_FILE, "w") as f:
            json.dump({"habits": habits, "day": day}, f)
    except OSError:
        pass


def run(display, keyboard, pet_state):
    habits, current_day = _load()
    selected_index = 0
    mode = MODE_BROWSE
    draft = ""

    _draw(display, habits, selected_index, mode, draft, current_day)

    while True:
        _update_safe()

        if keyboard.isChange() and keyboard.isPressed():
            chars = _chars(keyboard.getKeyState())

            if mode == MODE_BROWSE:
                if _hit(chars, ["`", "esc", "escape"]):
                    _save(habits, current_day)
                    return

                elif _hit(chars, [";", "w"]) and habits:
                    selected_index = (selected_index - 1) % len(habits)

                elif _hit(chars, [".", "s"]) and habits:
                    selected_index = (selected_index + 1) % len(habits)

                elif _hit(chars, ["\r", "\n", "enter"]) and habits:
                    _check_off(habits[selected_index], current_day, pet_state)
                    _save(habits, current_day)

                elif _hit(chars, ["\x08", "backspace", "bksp", "delete"]) and habits:
                    del habits[selected_index]
                    if selected_index >= len(habits) and selected_index > 0:
                        selected_index -= 1
                    _save(habits, current_day)

                elif _hit(chars, ["n"]):
                    current_day += 1
                    _save(habits, current_day)

                elif _hit(chars, ["t"]):
                    current_day += 1
                    _save(habits, current_day)

            elif mode == MODE_ADD:
                if _hit(chars, ["`", "esc", "escape"]):
                    mode = MODE_BROWSE
                    draft = ""

                elif _hit(chars, ["\r", "\n", "enter"]):
                    if draft.strip():
                        habits.append({"name": draft.strip()})

                elif _hit(chars, ["\x08", "backspace", "bksp"]):
                    draft = draft[:-1]

                else:
                    for c in chars:
                        if len(c) == 1 and len(draft) < MAX_NAME_LEN:
                            draft += c
                            break

            _draw(display, habits, selected_index, mode, draft, current_day)


def _check_off(habit, current_day, pet_state):
    if habit["last_day_done"] == current_day:
        return

    if habit["last_day_done"] == current_day - 1:
        habit["streak"] += 1
    else:
        habit["streak"] = 1

    habit["last_day_done"] = current_day
    pet_state.adjust_happiness(REWARD_HAPPINESS_PER_CHECK)
    pet_state.adjust_energy(REWARD_ENERGY_PER_CHECK)
    pet_state.save()


def _draw(display, habits, selected_index, mode, draft, current_day):
    ui.clear(display)
    ui.draw_header(display, NAME)

    if mode == MODE_ADD:
        display.setTextSize(1)
        display.setTextColor(0xFFFFFF, 0x000000)
        display.setCursor(6, 20)
        display.print("New habit:")
        display.setTextColor(0x00CED1, 0x000000)
        display.setCursor(6, 34)
        display.print(draft + "_")
        ui.draw_footer(display, "ENTER: save  ESC: cancel")
        return

    if not habits:
        display.setTextSize(1)
        display.setTextColor(0x888888, 0x000000)
        display.setCursor(6, 30)
        display.print("No habits yet. Press N to add one.")
        ui.draw_footer(display, "N:new  ESC:exit")
        return

    top = 20
    line_height = 14
    visible_count = 6

    start = 0
    if selected_index >= visible_count:
        start = selected_index - visible_count + 1
    end = min(start + visible_count, len(habits))

    for row, idx in enumerate(range(start, end)):
        y = top + row * line_height
        habit = habits[idx]
        is_selected = idx == selected_index
        done_today = habit["last_day_done"] == current_day

        marker = "[x]" if done_today else "[ ]"
        label = "{} {} ({}d)".format(marker, habit["name"][:14], habit["streak"])

        if is_selected:
            display.fillRect(0, y, ui.SCREEN_W, line_height, ui.COLOR_HIGHLIGHT_BG)
            fg, bg = ui.COLOR_HIGHLIGHT_FG, ui.COLOR_HIGHLIGHT_BG
        else:
            fg = 0x00FF00 if done_today else ui.COLOR_FG
            bg = ui.COLOR_BG

        display.setTextSize(1)
        display.setTextColor(fg, bg)
        display.setCursor(6, y + 3)
        display.print(label)

    ui.draw_footer(display, "Day {} N:new ENTER:check T:nextday".format(current_day))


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
