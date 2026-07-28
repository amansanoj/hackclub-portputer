import time
import ui

NAME = "Stopwatch"

REWARD_ENERGY = 5
MIN_SECONDS_FOR_REWARD = 60
MAX_LAPS_SHOWN = 4


def run(display, keyboard, pet_state):
    running = False
    elapsed_ms = 0
    last_resume_tick = None
    laps = []

    _draw(display, elapsed_ms, running, laps)

    while True:
        _update_safe()

        if keyboard.isChange() and keyboard.isPressed():
            chars = _chars(keyboard.getKeyState())

            if _hit(chars, ["`", "esc", "escape"]):
                return

            elif _hit(chars, ["\r", "\n", "enter"]):
                if running:
                    elapsed_ms += time.ticks_diff(time.ticks_ms(), last_resume_tick)
                    running = False
                else:
                    last_resume_tick = time.ticks_ms()
                    running = True

            elif _hit(chars, ["1"]) and running:
                if elapsed_ms >= MIN_SECONDS_FOR_REWARD * 1000:
                    pet_state.adjust_energy(REWARD_ENERGY)
                    pet_state.save()
                elapsed_ms = 0
                laps = []

        display_ms = elapsed_ms
        if running:
            display_ms += time.ticks_diff(time.ticks_ms(), last_resume_tick)

        _draw(display, display_ms, running, laps)
        time.sleep_ms(50)


def _format_time(ms):
    total_seconds = ms // 1000
    minutes = total_seconds // 60
    seconds = total_seconds % 60
    hundredths = (ms % 1000) // 10
    return "{:02d}:{:02d}.{02d}".format(minutes, seconds, hundredths)


def _draw(display, elapsed_ms, running, laps):
    ui.clear(display)
    ui.draw_header(display, NAME)

    time_str = _format_time(elapsed_ms)
    ui.draw_centered_text(
        display, time_str, 30, size=3, color=0x00FF00 if running else 0xFFFFFF
    )

    status = "RUNNING" if running else "STOPPED"
    ui.draw_centered_text(
        display, status, 60, size=1, color=0x00CED1 if running else 0x888888
    )

    display.setTextSize(1)
    display.setTextColor(0xFFFFFF, 0x000000)
    for i, lap_ms in enumerate(laps):
        y = 74 + i * 12
        display.setCursor(10, y)
        display.setTextColor(0x888888, 0x000000)
        display.print("Lap {}: {}".format(len(laps) - 1, _format_time(lap_ms)))

    ui.draw_footer(display, "ENTER:start/stop L:lap R:reset ESC:exit")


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
