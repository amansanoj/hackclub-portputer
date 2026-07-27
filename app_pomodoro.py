import time
import ui

NAME = "Pomodoro Timer"

WORK_SECONDS = 25 * 60
REWARD_ENERGY = 10
REWARD_HAPPINESS = 5


def run(display, keyboard, pet_state):
    remaining = WORK_SECONDS
    running = False
    last_tick = time.ticks_ms()

    while True:
        M5_update_safe()

        # input
        if keyboard.isChange() and keyboard.isPressed():
            key_state = keyboard.getKeyState()
            chars = _chars(key_state)

            if _hit(chars, ["\r", "\n", "enter"]):
                running = not running
                last_tick = time.ticks_ms()

            if _hit(chars, ["`", "esc", "escape"]):
                return

        # timer tick
        if running:
            now = time.ticks_ms()
            elapsed = time.ticks_diff(now, last_tick)
            if elapsed >= 1000:
                ticks_to_apply = elapsed // 1000
                remaining -= ticks_to_apply
                last_tick = now

                if remaining <= 0:
                    remaining = 0
                    _complete(pet_state)
                    _draw(display, remaining, running=False, done=True)
                    time.sleep(2)
                    return

        _draw(display, remaining, running, done=False)
        time.sleep_ms(50)


def _complete(pet_state):
    pet_state.adjust_energy(REWARD_ENERGY)
    pet_state.adjust_happiness(REWARD_HAPPINESS)
    pet_state.save()


def _draw(display, remaining, running, done):
    ui.clear(display)
    ui.draw_header(display, NAME)

    mins = remaining // 60
    secs = remaining % 60
    time_str = "{:02d}:{02d}".format(mins, secs)

    if done:
        ui.draw_centered_text(
            display,
            "DONE! +{}E +{}H".format(REWARD_ENERGY, REWARD_HAPPINESS),
            55,
            size=1,
            color=0x00FF00,
        )
    else:
        ui.draw_centered_text(display, time_str, 45, size=3)

    fraction = 1.0 - (remaining / WORK_SECONDS)
    ui.draw_progress_bar(display, 20, 90, 200, 14, fraction)

    status = "RUNNING" if running else "PAUSED"
    ui.draw_centered_text(
        display, status, 108, size=1, color=0x00CED1 if running else 0x888888
    )

    ui.draw_footer(display, "ENTER:start/pause  ESC:exit")


def M5_update_safe():
    try:
        import M5

        M5.update()
    except Exception:
        pass


def _chars(key_state):
    try:
        return [k.lower() for k in key_state] if key_state else []
    except TypeError:
        return []


def _hit(chars, targets):
    return any(t in chars for t in targets)
