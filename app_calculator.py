import ui

NAME = "Calculator"

REWARD_HAPPINESS_PER_CALC = 2
ALLOWED_CHARS = set("0123456789+-*/(). ")


def run(display, keyboard, pet_state):
    expression = ""
    result_str = ""
    error = False

    _draw(display, expression, result_str, error)

    while True:
        _update_safe()

        if keyboard.isChange() and keyboard.isPressed():
            key_state = keyboard.getKeyState()
            chars = _chars(key_state)

        if _hit(chars, ["`", "esc", "escape"]):
            return

        elif _hit(chars, ["\r", "\n", "enter"]):
            result_str, error = _evaluate(expression)
            if not error:
                pet_state.adjust_happiness(REWARD_HAPPINESS_PER_CALC)
                pet_state.save()

        elif _hit(chars, ["\x08", "backspace", "bksp"]):
            expression = expression[:-1]
            result_str = ""
            error = False

        elif _hit(chars, ["delete", "ctrl+c", "clear"]):
            expression = ""
            result_str = ""
            error = False

        else:
            for c in chars:
                if len(c) == 1 and c in ALLOWED_CHARS:
                    expression += c
                    result_str = ""
                    error = False
                    break

        _draw(display, expression, result_str, error)


def _evaluate(expression):
    if not expression.strip():
        return "", False
    try:
        value = eval(expression, {"__builtins__": {}}, {})
        return _format_number(value), False
    except (SyntaxError, ZeroDivisionError, ValueError, TypeError):
        return "ERROR", True


def _format_number(value):
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value)


def _draw(display, expression, result_str, error):
    ui.clear(display)
    ui.draw_header(display, NAME)

    display.setTextSize(2)
    display.setTextColor(0xFFFFFF, 0x000000)
    display.setCursor(6, 24)

    display.print(expression[-18:] if expression else "_")

    color = 0xFF0000 if error else 0x00FF00
    display.setTextSize(2)
    display.setTextColor(color, 0x000000)
    display.setCursor(6, 55)
    display.print(result_str)

    ui.draw_footer(display, "ENTER:=  DEL:clear  ESC:exit")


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
