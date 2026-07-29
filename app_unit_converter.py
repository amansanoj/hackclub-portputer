import ui

NAME = "Unit Convert"

REWARD_HAPPINESS = 1

LENGTH_UNITS = [
    ("m", 1.0),
    ("km", 1000.0),
    ("cm", 0.01),
    ("mi", 1609.344),
    ("ft", 0.3048),
    ("in", 0.0254),
]

WEIGHT_UNITS = [
    ("kg", 1.0),
    ("g", 0.001),
    ("lb", 0.453592),
    ("oz", 0.0283495),
]

TEMP_UNITS = ["c", "F", "K"]

CATEGORIES = ["Length", "Weight", "Temp"]


def run(display, keyboard, pet_state):
    category_index = 0
    from_index = 0
    to_index = 1
    input_str = ""

    _draw(display, category_index, from_index, to_index, input_str, None)

    while True:
        _update_safe()

        if keyboard.isChange() and keyboard.isPressed():
            chars = _chars(keyboard.getKeyState())

            if _hit(chars, ["`", "esc", "escape"]):
                return

            elif _hit(chars, ["c"]):
                category_index = (category_index + 1) % len(CATEGORIES)
                from_index = 0
                to_index = 1
                input_str = ""

            elif _hit(chars, ["f"]):
                units = _units_for_category(category_index)
                from_index = (from_index + 1) % len(units)
                if from_index == to_index:
                    to_index = (to_index + 1) % len(units)

            elif _hit(chars, ["t"]):
                units = _units_for_category(category_index)
                to_index = (to_index + 1) % len(units)
                if to_index == from_index:
                    to_index = (to_index + 1) % len(units)

            elif _hit(chars, ["\x08", "backspace", "bksp"]):
                input_str = input_str[:-1]

            elif _hit(chars, ["\r", "\n", "enter"]):
                if input_str.strip():
                    pet_state.adjust_happiness(REWARD_HAPPINESS)
                    pet_state.save()

            else:
                for c in chars:
                    if len(c) == 1 and c in "0.123456789.-":
                        input_str += c
                        break

            result = _convert(category_index, from_index, to_index, input_str)
            _draw(display, category_index, from_index, to_index, input_str, result)


def _units_for_category(category_index):
    category = CATEGORIES[category_index]
    if category == "Length":
        return [u[0] for u in LENGTH_UNITS]
    elif category == "Weight":
        return [u[0] for u in WEIGHT_UNITS]
    else:
        return TEMP_UNITS


def _convert(category_index, from_index, to_index, input_str):
    if not input_str.strip():
        return None
    try:
        value = float(input_str)
    except ValueError:
        return None

    category = CATEGORIES[category_index]

    if category == "Length":
        from_factor = LENGTH_UNITS[from_index][1]
        to_factor = LENGTH_UNITS[to_index][1]
        base = value * from_factor
        return base / to_factor

    elif category == "Weight":
        from_factor = WEIGHT_UNITS[from_index][1]
        to_factor = WEIGHT_UNITS[to_index][1]
        base = value * from_factor
        return base / to_factor

    else:
        from_unit = TEMP_UNITS[from_index]
        to_unit = TEMP_UNITS[to_index]

        if from_unit == "C":
            celsius = value
        elif from_unit == "F":
            celsius = (value - 32) * 5 / 9
        else:
            celsius = value - 273.15

        if to_unit == "C":
            return celsius
        elif to_unit == "F":
            return celsius * 9 / 5 + 32
        else:
            return celsius + 273.15


def _format_result(value):
    if value is None:
        return "--"
    rounded = round(value, 3)
    if rounded == int(rounded):
        return str(int(rounded))
    return str(rounded)


def _draw(display, category_index, from_index, to_index, input_str, result):
    ui.clear(display)
    ui.draw_header(display, NAME)

    units = _units_for_category(category_index)

    display.setTextSize(1)
    display.setTextColor(0x00CED1, 0x000000)
    display.setCursor(6, 20)
    display.print("Category: {}".format(CATEGORIES[category_index]))

    display.setTextColor(0xFFFFFF, 0x000000)
    display.setCursor(6, 34)
    display.print("From: {}  To: {}".format(units[from_index], units[to_index]))

    display.setTextSize(2)
    display.setTextColor(0xFFFFFF, 0x000000)
    display.setCursor(6, 52)
    display.print((input_str or "0") + "_")

    display.setTextSize(2)
    display.setTextColor(0x00FF00, 0x000000)
    display.setCursor(6, 70)
    display.print("= " + _format_result(result))

    ui.draw_footer(display, "C:category F/T:units ENTER:confirm")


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
