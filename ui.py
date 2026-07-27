SCREEN_W = 240
SCREEN_H = 135

COLOR_BG = 0x000000
COLOR_FG = 0xFFFFFF
COLOR_HIGHLIGHT_BG = 0xFFFFFF
COLOR_HIGHLIGHT_FG = 0x000000
COLOR_ACCENT = 0x00CED1
COLOR_DIM = 0x888888


def clear(display, color=COLOR_BG):
    display.fillScreen(color)


def draw_header(display, title):
    display.fillRect(0, 0, SCREEN_W, 16, COLOR_ACCENT)
    display.setTextSize(1)
    display.setTextColor(COLOR_BG, COLOR_ACCENT)
    display.setCursor(4, 4)
    display.print(title)


def draw_footer(display, hint):
    display.setTextSize(1)
    display.setTextColor(COLOR_DIM, COLOR_BG)
    display.setCursor(4, SCREEN_H - 10)
    display.print(hint)


def draw_list_menu(
    display, items, selected_index, top=20, line_height=16, visible_count=6
):
    if not items:
        display.setTextSize(1)
        display.setTextColor(COLOR_DIM, COLOR_BG)
        display.setCursor(4, top)
        display.print("(nothing here)")
        return

    start = 0
    if selected_index >= visible_count:
        start = selected_index - visible_count + 1
    end = min(start + visible_count, len(items))

    for row, idx in enumerate(range(start, end)):
        y = top + row * line_height
        label = items[idx]
        is_selected = idx == selected_index

        if is_selected:
            display.fillRect(0, y, SCREEN_W, line_height, COLOR_HIGHLIGHT_BG)
            fg = COLOR_HIGHLIGHT_FG
            bg = COLOR_HIGHLIGHT_BG
        else:
            fg = COLOR_FG
            bg = COLOR_BG

        display.setTextSize(1)
        display.setTextColor(fg, bg)
        display.setCursor(6, y + 4)
        display.print(label)

    if start > 0:
        display.setTextColor(COLOR_DIM, COLOR_BG)
        display.setCursor(SCREEN_W - 10, top)
        display.print("^")
    if end < len(items):
        display.setTextColor(COLOR_DIM, COLOR_BG)
        display.setCursor(SCREEN_W - 10, top + (visible_count - 1) * line_height)
        display.print("v")


def draw_centered_text(display, text, y, size=2, color=COLOR_FG):
    char_w = 6 * size
    text_w = char_w * len(text)
    x = max(0, (SCREEN_W - text_w) // 2)
    display.setTextSize(size)
    display.setTextColor(color, COLOR_BG)
    display.setCursor(x, y)
    display.print(text)


def draw_progress_bar(display, x, y, w, h, fraction, color=COLOR_ACCENT):
    fraction = max(0.0, min(1.0, fraction))
    display.drawRect(x, y, w, h, COLOR_FG)
    fill_w = int((w - 2) * fraction)
    if fill_w > 0:
        display.fillRect(x + 1, y + 1, fill_w, h - 2, color)
