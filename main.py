import os
import gc
import time

import M5
from M5 import Display, Keyboard

import ui
from pet import PetState

# Plugin discovery

APP_PREFIX = "app_"
APP_SUFFIX = ".py"


def discover_apps():
    apps = []

    try:
        filenames = os.listdir("/")
    except OSError:
        filenames = os.listdir()

    for fname in sorted(filenames):
        if not fname.startswith(APP_PREFIX) or not fname.endswith(APP_SUFFIX):
            continue

        module_name = fname[: -len(APP_SUFFIX)]

        try:
            module = __import__(module_name)
        except Exception as e:
            print("[main] Failed to import {}: {}".format(fname, e))
            continue

        if not hasattr(module, "NAME"):
            print("[main] Skipping {}: missing NAME".format(fname))
            continue
        if not hasattr(module, "run"):
            print("[main] Skipping {}: missing run()".format(fname))
            continue

        apps.append({"name": module.NAME, "module": module})

    return apps


# Hardware init


def init_hardware():
    M5.begin()
    Display.setRotation(1)
    Display.setBrightness(80)
    Display.fillScreen(0x000000)
    return Display, Keyboard


# Main menu loop

# How often to apply positive stat decay while sitting on the menu.
DECAY_INTERVAL_MS = 60_000  # once a minute


def draw_menu(display, pet_state, apps, selected_index):
    ui.clear(display)
    ui.draw_header(display, "Productivity Pet")

    pet_state.draw(display, x=150, y=18, scale=1)

    labels = [a["name"] for a in apps]
    ui.draw_list_menu(
        display, labels, selected_index, top=44, line_height=14, visible_count=5
    )

    ui.draw_footer(display, "ENTER:open  UP/DOWN:nav")
    display.display() if hasattr(display, "display") else None


def run_menu(display, keyboard, pet_state, apps):
    selected_index = 0
    last_decay_tick = time.ticks_ms()
    needs_redraw = True

    while True:
        M5.update()

        now = time.ticks_ms()
        if time.ticks_diff(now, last_decay_tick) >= DECAY_INTERVAL_MS:
            pet_state.tick_decay(happiness_decay=1, energy_decay=1)
            pet_state.save()
            last_decay_tick = now
            needs_redraw = True

        if keyboard.isChange():
            if keyboard.isPressed():
                key_state = keyboard.getKeyState()

                if _key_hit(key_state, [";", "w"]):
                    selected_index = (selected_index - 1) % max(1, len(apps))
                    needs_redraw = True
                elif _key_hit(key_state, [".", "s"]):
                    selected_index = (selected_index + 1) % max(1, len(apps))
                    needs_redraw = True
                elif _key_hit(key_state, ["\r", "\n", "enter"]):
                    if apps:
                        _launch_app(display, keyboard, pet_state, apps[selected_index])
                        needs_redraw = True

        if needs_redraw:
            draw_menu(display, keyboard, pet_state, apps, selected_index)
            needs_redraw = False

        time.sleep_ms(20)


def _key_hit(key_state, targets):
    try:
        pressed_chars = [k.lower() for k in key_state] if key_state else []
    except TypeError:
        pressed_chars = []

    for t in targets:
        if t in pressed_chars:
            return True
    return False


def _launch_app(display, keyboard, pet_state, app_entry):
    module = app_entry["module"]
    name = app_entry["name"]

    try:
        module.run(display, keyboard, pet_state)
    except Exception as e:
        print("[main] App '{}' crashed: {}".format(name, e))
        ui.clear(display)
        ui.draw_header(display, "App Error")
        display.setTextSize(1)
        display.setTextColor(0xFF0000, 0x000000)
        display.setCursor(4, 30)
        display.print("{} crashed:".format(name))
        display.setCursor(4, 45)
        display.print(str(e)[:34])
        ui.draw_footer(display, "returning to menu...")
        time.sleep(2)

    pet_state.save()
    gc.collect()


# Boot sequence


def main():
    display, keyboard = init_hardware()

    pet_state = PetState()

    ui.clear(display)
    ui.draw_header(display, "Productivity Pet")
    display.setTextSize(1)
    display.setTextColor(0xFFFFFF, 0x000000)
    display.setCursor(4, 40)
    display.print("Scanning for apps...")

    apps = discover_apps()

    if not apps:
        display.setCursor(4, 55)
        display.setTextColor(0xFFA500, 0x000000)
        display.print("No app_*.py files found.")
        time.sleep(1)

    run_menu(display, keyboard, pet_state, apps)


if __name__ == "__main__":
    main()
