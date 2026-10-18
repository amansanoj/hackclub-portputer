# Productivity Pet
A little virtual pet that lives on an M5Stack Cardputer. It has Happiness and Energy stats that slowly drop over time and the only way to keep it happy is to actuall use the productivity apps built into the device.

## How it works
main.py scans the filesystem for any file named app_*.py and adds each one to the main menu automatically. Each app is a self-contained plugin. It just needs a NAME string and a run(display, keyboard, pet_state) function.

This means adding a new feature is just placing a new app_whatever.py file onto the device.

## Files
- main.py: boot loop, app discovery, main menu, keyboard nav
- pet.py: pet stats, draws the ASCII face (^_^)
- ui.py: shared drawing helpers so every app stays consistent

## Apps
- app_pomodoro.py: 25 min focus timer that rewards the pet when it finishes
- app_calculator.py: calculator (-_-)
- app_password.py: generates passwords in Apple's Password app style
- app_todo.py: to-do list
- app_habits.py: daily habit tracker
- app_typing_test: Monkeytype style typing test
- app_dice.py: dice roller (d4,d6,...,d100)
- app_unit_converter.py: length/weight/temp converter

## Controls
`;`/`.`/`Enter`/`Esc` or for up/down/select/back respectively

## Adding a new app
Make a new file called app_whatever.py

```py
NAME = "Your Thing"

def run(display, keyboard, pet_state):
    # app code
    # call pet_state.adjust_happiness(n) etc
    pass
```

Put it in the main folder and voila

## Notes
- I haven't tested this on real hardware yet so some of the M5.Display/M5.Keyboard calls might need tweaks once I actually flash it.
- Made for [Hack Club's Portputer YSWS](https://portputer.hackclub.com)
