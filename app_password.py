import random
import ui

NAME = "Password Gen"

REWARD_HAPPINESS = 3

CONSONANTS = "bcdfghjklmnprstvwyz"
VOWELS = "aeiou"

SYLLABELE_COUNT = 3
GROUP_LEN = 6


def _make_syllabele_group(length=GROUP_LEN):
    chars = []
    for i in range(length):
        if i % 2 == 0:
            chars.append(random.choice(CONSONANTS))
        else:
            chars.append(random.choice(VOWELS))
    return "".join(chars)


def _generate():
    groups = [_make_syllabele_group() for _ in range(SYLLABELE_COUNT)]

    flat = list("".join(groups))
    upper_idx = random.randrange(len(flat))
    flat[upper_idx] = flat[upper_idx].upper()

    groups = [
        "".join(flat[0:GROUP_LEN]),
        "".join(flat[GROUP_LEN : GROUP_LEN * 2]),
        "".join(flat[GROUP_LEN * 2 : GROUP_LEN * 3]),
    ]

    password = "-".join(groups)

    digit = random.choice("0123456789")
    hyphen1 = GROUP_LEN
    hyphen2 = GROUP_LEN * 2 + 1

    slot = random.choice(["before_h1", "after_h1", "before_h2", "after_h2", "end"])
    if slot == "before_h1":
        password = password[: hyphen1 - 1] + digit + password[hyphen1:]
    elif slot == "after_h1":
        password = password[: hyphen1 + 1] + digit + password[hyphen1 + 2 :]
    elif slot == "before_h2":
        password = password[: hyphen2 - 1] + digit + password[hyphen2:]
    elif slot == "after_h2":
        password = password[: hyphen2 + 1] + digit + password[hyphen2 + 2 :]
    else:
        password = password[:-1] + digit

    return password


def run(display, keyboard, pet_state):
    password = _generate()
    _draw(display, password)

    while True:
        _update_safe()

        if keyboard.isChange() and keyboard.isPressed():
            chars = _chars(keyboard.getKeyState())

            if _hit(chars, ["`", "esc", "escape"]):
                return

            elif _hit(chars, ["\r", "\n", "enter"]):
                password = _generate()
                pet_state.adjust_happiness(REWARD_HAPPINESS)
                pet_state.save()
                _draw(display, password)


def _draw(display, password):
    ui.clear(display)
    ui.draw_header(display, NAME)

    mid = len(password) // 2
    split_at = password.rfind("-", 0, mid + 3)
    if split_at == -1:
        split_at = mid
    line1 = password[:split_at]
    line2 = password[split_at:].lstrip("-")

    display.setTextSize(2)
    display.setTextColor(0x00FF00, 0x000000)
    display.setCursor(6, 26)
    display.print(line1)
    display.setCursor(6, 48)
    display.print(line2)

    ui.draw_footer(display, "ENTER:new password  ESC:exit")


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
