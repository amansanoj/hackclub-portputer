import time
import random
import ui

NAME = "Typing Test"

WORD_POOL = [
    "the",
    "be",
    "of",
    "and",
    "a",
    "to",
    "in",
    "he",
    "have",
    "it",
    "that",
    "for",
    "they",
    "I",
    "with",
    "as",
    "not",
    "on",
    "she",
    "at",
    "by",
    "this",
    "we",
    "you",
    "do",
    "but",
    "from",
    "or",
    "which",
    "one",
    "would",
    "all",
    "will",
    "there",
    "say",
    "who",
    "make",
    "when",
    "can",
    "more",
    "if",
    "no",
    "man",
    "out",
    "other",
    "so",
    "what",
    "time",
    "up",
    "go",
    "about",
    "than",
    "into",
    "could",
    "state",
    "only",
    "new",
    "year",
    "some",
    "take",
    "come",
    "these",
    "know",
    "see",
    "use",
    "get",
    "like",
    "then",
    "first",
    "any",
    "work",
    "now",
    "may",
    "such",
    "give",
    "over",
    "think",
    "most",
    "even",
    "find",
    "day",
    "also",
    "after",
    "way",
    "many",
    "must",
    "look",
    "before",
    "great",
    "back",
    "through",
    "long",
    "where",
    "much",
    "should",
    "well",
    "people",
    "down",
    "own",
    "just",
    "because",
    "good",
    "each",
    "those",
    "feel",
    "seem",
    "how",
    "high",
    "too",
    "place",
    "little",
    "world",
    "very",
    "still",
    "nation",
    "hand",
    "old",
    "life",
    "tell",
    "write",
    "become",
    "here",
    "show",
    "house",
    "both",
    "between",
    "need",
    "mean",
    "call",
    "develop",
    "under",
    "last",
    "right",
    "move",
    "thing",
    "general",
    "school",
    "never",
    "same",
    "another",
    "begin",
    "while",
    "number",
    "part",
    "turn",
    "real",
    "leave",
    "might",
    "want",
    "point",
    "form",
    "off",
    "child",
    "few",
    "small",
    "since",
    "against",
    "ask",
    "late",
    "home",
    "interest",
    "large",
    "person",
    "end",
    "open",
    "public",
    "follow",
    "during",
    "present",
    "without",
    "again",
    "hold",
    "govern",
    "around",
    "possible",
    "head",
    "consider",
    "word",
    "program",
    "problem",
    "however",
    "lead",
    "system",
    "set",
    "order",
    "eye",
    "plan",
    "run",
    "keep",
    "face",
    "fact",
    "group",
    "play",
    "stand",
    "increase",
    "early",
    "course",
    "change",
    "help",
    "line",
]

WORD_COUNT = 15
REWARD_ENERGY_BASE = 3
REWARD_ENERGY_MAX_BONUS = 10

MODE_WAITING = "waiting"
MODE_TYPING = "typing"
MODE_DONE = "done"


def run(display, keyboard, pet_state):
    words = _pick_words()
    typed_words = []
    current_word = ""
    mode = MODE_WAITING
    start_tick = None
    end_tick = None

    total_keys_pressed = 0
    correct_keys_pressed = 0
    total_chars_typed = 0
    correct_chars_typed = 0

    _draw(
        display,
        words,
        typed_words,
        current_word,
        mode,
        start_tick,
        total_keys_pressed,
        correct_keys_pressed,
        total_chars_typed,
        correct_chars_typed,
    )

    while True:
        _update_safe()

        if keyboard.isChange() and keyboard.isPressed():
            chars = _chars(keyboard.getKeyState())

            if _hit(chars, ["`", "esc", "escape"]):
                return

            if mode == MODE_DONE:
                if _hit(chars, ["\r", "\n", "enter"]):
                    words = _pick_words()
                    typed_words = []
                    current_word = ""
                    mode = MODE_WAITING
                    start_tick = None
                    end_tick = None
                    total_keys_pressed = 0
                    correct_keys_pressed = 0
                    total_chars_typed = 0
                    correct_chars_typed = 0

            else:
                if _hit(chars, ["\x08", "backspace", "bksp"]):
                    if current_word:
                        current_word = current_word[:-1]

                elif _hit(chars, [" ", "space"]):
                    target = (
                        words[len(typed_words)] if len(typed_words) < len(words) else ""
                    )

                    total_keys_pressed += 1
                    total_chars_typed += 1
                    is_word_correct = current_word == target
                    if is_word_correct:
                        correct_keys_pressed += 1
                        correct_chars_typed += len(current_word) + 1

                    if current_word or len(typed_words) < len(words):
                        typed_words.append(
                            {"text": current_word, "correct": is_word_correct}
                        )

                        if len(typed_words) == len(words):
                            end_tick = time.ticks_ms()
                            mode = MODE_DONE
                            _reward(
                                pet_state,
                                correct_chars_typed,
                                total_chars_typed,
                                correct_keys_pressed,
                                total_keys_pressed,
                                start_tick,
                                end_tick,
                            )

                else:
                    for c in chars:
                        if len(c) == 1 and c.isalpha():
                            if mode == MODE_WAITING:
                                mode = MODE_TYPING
                                start_tick = time.ticks_ms()

                            target = (
                                words[len(typed_words)]
                                if len(typed_words) < len(words)
                                else ""
                            )
                            pos = len(current_word)
                            total_keys_pressed += 1
                            total_chars_typed += 1
                            if pos < len(target) and c == target[pos]:
                                correct_keys_pressed += 1

                            current_word += c
                            break

                    _draw(
                        display,
                        words,
                        typed_words,
                        current_word,
                        mode,
                        start_tick,
                        total_keys_pressed,
                        correct_keys_pressed,
                        total_chars_typed,
                        correct_chars_typed,
                    )
                    time.sleep_ms(100)


def _pick_words():
    return [random.choice(WORD_POOL) for _ in range(WORD_COUNT)]


def _compute_standard_wpm(correct_chars_typed, start_tick, end_tick):
    elapsed_minutes = time.ticks_diff(end_tick, start_tick) / 1000 / 60
    if elapsed_minutes <= 0:
        return 0
    return round((correct_chars_typed / 5) / elapsed_minutes)


def _compute_raw_wpm(total_chars_typed, start_tick, end_tick):
    elapsed_minutes = time.ticks_diff(end_tick, start_tick) / 1000 / 60
    if elapsed_minutes <= 0:
        return 0
    return round((total_chars_typed / 5) / elapsed_minutes)


def _compute_accuracy(correct_keys_pressed, total_keys_pressed):
    if total_keys_pressed == 0:
        return 100
    return round(100 * correct_keys_pressed / total_keys_pressed)


def _reward(
    pet_state,
    correct_chars_typed,
    total_chars_typed,
    correct_keys_pressed,
    total_keys_pressed,
    start_tick,
    end_tick,
):
    wpm = _compute_standard_wpm(correct_chars_typed, start_tick, end_tick)
    accuracy = _compute_accuracy(correct_keys_pressed, total_keys_pressed)

    performance_score = min(1.0, (wpm / 60) * (accuracy / 100))
    bonus = round(REWARD_ENERGY_MAX_BONUS * performance_score)

    pet_state.adjust_energy(REWARD_ENERGY_BASE + bonus)
    pet_state.save()


def _draw(
    display,
    words,
    typed_words,
    current_word,
    mode,
    start_tick,
    total_keys_pressed,
    correct_keys_pressed,
    total_chars_typed,
    correct_chars_typed,
):
    ui.clear(display)
    ui.draw_header(display, NAME)

    if mode == MODE_DONE:
        end_tick = time.ticks_ms()
        wpm = _compute_standard_wpm(correct_chars_typed, start_tick, end_tick)
        raw_wpm = _compute_raw_wpm(total_chars_typed, start_tick, end_tick)
        accuracy = _compute_accuracy(correct_keys_pressed, total_keys_pressed)

        ui.draw_centered_text(display, "{} WPM".format(wpm), 26, size=3, color=0x00FF00)
        ui.draw_centered_text(
            display,
            "raw {} acc {}%".format(raw_wpm, accuracy),
            58,
            size=1,
            color=0x888888,
        )
        correct_words = sum(1 for w in typed_words if w["correct"])
        ui.draw_centered_text(
            display,
            "{}/{} words correct".format(correct_words, len(words)),
            72,
            size=1,
            color=0x888888,
        )
        ui.draw_footer(display, "ENTER:try again  ESC:exit")
        return

    display.setTextSize(1)
    x, y = 6, 24
    char_w = 6

    for i, target_word in enumerate(words):
        if i < len(typed_words):
            color = 0x00FF00 if typed_words[i]["correct"] else 0xFF0000
            word_str = target_word
        elif i == len(typed_words):
            color = 0x00CED1
            word_str = target_word
        else:
            color = 0xFFFFFF
            word_str = target_word

        word_w = char_w * len(word_str)
        if x + word_w > ui.SCREEN_W - 6:
            x = 6
            y += 12

        display.setTextColor(color, 0x000000)
        display.setCursor(x, y)
        display.print(word_str)
        x += word_w + char_w

    display.setTextColor(0xFFFFFF, 0x000000)
    display.setCursor(6, y + 20)
    display.print("> " + current_word + "_")

    if mode == MODE_TYPING and start_tick is not None:
        elapsed_s = time.ticks_diff(time.ticks_ms(), start_tick) / 1000
        live_wpm = _compute_standard_wpm(
            correct_chars_typed, start_tick, time.ticks_ms()
        )
        live_accuracy = _compute_accuracy(correct_keys_pressed, total_keys_pressed)
        display.setTextColor(0x00CED1, 0x000000)
        display.setCursor(6, y + 34)
        display.print(
            "{:.0f}s {} wpm {}% {}/{}".format(
                elapsed_s, live_wpm, live_accuracy, len(typed_words), len(words)
            )
        )

    elif mode == MODE_WAITING:
        display.setTextColor(0x888888, 0x000000)
        display.setCursor(6, y + 34)
        display.print("start typing...")

    ui.draw_footer(display, "SPACE: next word  ESC:exit")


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
