import random
import ui

NAME = "Dice Roller"

REWARD_HAPPINESS = 1

DIE_SIZES = [4, 6, 8, 10, 12, 20, 100]

MAX_HISTORY = 5


def run(display, keyboard, pet_state):
    die_index = 1
    num_dice = 1
    history = []

    _draw(display, DIE_SIZES[die_index], num_dice, history)

    while True:
        _update_safe()

        if keyboard.isChange() and keyboard.isPressed():
            chars = _chars(keyboard.getKeyState())

            if _hit(chars, ["`", "esc", "escape"]):
                return

            elif _hit(chars, ["\r", "\n", "enter", " ", "space"]):
                die_size = DIE_SIZES[die_index]
                results = [random.randint(1, die_size) for _ in range(num_dice)]
                total = sum(results)
                history.insert(0, (results, total))
                history = history[:MAX_HISTORY]
                pet_state.adjust_happiness(REWARD_HAPPINESS)
                pet_state.save()

            elif _hit(chars, ["d"]):
                die_index = (die_index + 1) % len(DIE_SIZES)

            elif _hit(chars, [";", "w"]):
                num_dice = min(6, num_dice + 1)

            elif _hit([".", "s"]):
                num_dice = max(1, num_dice - 1)

            _draw(display, DIE_SIZES[die_index], num_dice, history)


def _draw(display, die_size, num_dice, history):
    ui.clear(display)
    ui.draw_header(display, NAME)

    display.setTextSize(1)
    display.setTextColor(0x00CED1, 0x000000)
    display.setCursor(6, 20)
    display.print("{} x d{}".format(num_dice, die_size))

    if history:
        results, total = history[0]
        result_str = (
            "+".join(str(r) for r in results) if len(results) > 1 else str(results[0])
        )
        ui.draw_centered_text(display, result_str, 36, size=2, color=0x00FF00)
        if len(results) > 1:
            ui.draw_centered_text(
                display, "= {}".format(total), 60, size=1, color=0x888888
            )
        else:
            ui.draw_centered_text(
                display, "press ENTER to roll", 45, size=1, color=0x888888
            )

        display.setTextSize(1)
        display.setTextColor(0x888888, 0x000000)
        for i, (results, total) in enumerate(history[1:4], start=1):
            y = 76 + (i - 1) * 12
            result_str = "+".join(str(r) for r in results)
            display.setCursor(6, y)
            display.print("{} = {}".format(result_str, total))

        ui.draw_footer(display, "ENTER:roll  D:die  ;/.:count  ESC:exit")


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
