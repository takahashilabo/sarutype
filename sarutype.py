#!/usr/bin/env python3
"""sarutype - Terminal typing speed test inspired by Monkeytype"""

import curses
import random
import time

WORDS = [
    "the", "be", "to", "of", "and", "a", "in", "that", "have", "it",
    "for", "not", "on", "with", "he", "as", "you", "do", "at", "this",
    "but", "his", "by", "from", "they", "we", "say", "her", "she", "or",
    "an", "will", "my", "one", "all", "would", "there", "their", "what",
    "so", "up", "out", "if", "about", "who", "get", "which", "go", "me",
    "when", "make", "can", "like", "time", "no", "just", "him", "know",
    "take", "people", "into", "year", "your", "good", "some", "could",
    "them", "see", "other", "than", "then", "now", "look", "only", "come",
    "its", "over", "think", "also", "back", "after", "use", "two", "how",
    "our", "work", "first", "well", "way", "even", "new", "want", "because",
    "any", "these", "give", "day", "most", "us", "great", "between", "need",
    "large", "often", "hand", "high", "place", "hold", "turn", "help", "here",
    "around", "every", "still", "right", "move", "live", "long", "down",
    "point", "play", "small", "number", "off", "always", "next", "food",
    "below", "never", "start", "city", "earth", "eye", "light", "thought",
    "head", "under", "story", "left", "few", "while", "along", "might",
    "close", "seem", "side", "open", "begin", "life", "those", "both",
    "paper", "together", "group", "run", "write", "set", "same", "show",
    "must", "form", "air", "animal", "house", "page", "letter", "mother",
    "answer", "found", "study", "still", "learn", "plant", "cover", "feet",
    "rock", "near", "river", "once", "enough", "almost", "above", "girl",
]

WORD_COUNT = 25

C_CORRECT = 1
C_WRONG = 2
C_PENDING = 3
C_CURSOR = 4
C_TITLE = 5
C_DIM = 6
C_HIGHLIGHT = 7


def generate_text(n: int = WORD_COUNT) -> str:
    return " ".join(random.choices(WORDS, k=n))


def make_lines(target: str, max_width: int) -> list[tuple[str, int]]:
    """Split target into (line_text, char_offset_in_target) pairs."""
    words = target.split(" ")
    lines: list[tuple[str, int]] = []
    current_words: list[str] = []
    current_len = 0
    char_offset = 0

    for word in words:
        new_len = current_len + (1 if current_words else 0) + len(word)
        if current_words and new_len > max_width:
            line_text = " ".join(current_words)
            lines.append((line_text, char_offset))
            char_offset += len(line_text) + 1  # +1 for the space between lines
            current_words = [word]
            current_len = len(word)
        else:
            current_words.append(word)
            current_len = new_len

    if current_words:
        lines.append((" ".join(current_words), char_offset))

    return lines


def setup_colors() -> None:
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(C_CORRECT, curses.COLOR_GREEN, -1)
    curses.init_pair(C_WRONG, curses.COLOR_RED, -1)
    curses.init_pair(C_PENDING, curses.COLOR_WHITE, -1)
    curses.init_pair(C_CURSOR, curses.COLOR_YELLOW, -1)
    curses.init_pair(C_TITLE, curses.COLOR_CYAN, -1)
    curses.init_pair(C_DIM, 8, -1)  # dark gray (may fall back to black)
    curses.init_pair(C_HIGHLIGHT, curses.COLOR_YELLOW, -1)


def safe_addstr(stdscr, row: int, col: int, text: str, attr: int = 0) -> None:
    height, width = stdscr.getmaxyx()
    if row < 0 or row >= height or col < 0:
        return
    max_len = width - col - 1
    if max_len <= 0:
        return
    try:
        stdscr.addstr(row, col, text[:max_len], attr)
    except curses.error:
        pass


def render(
    stdscr,
    target: str,
    typed: str,
    lines: list[tuple[str, int]],
    start_row: int,
    margin: int,
    elapsed: float | None,
) -> None:
    height, width = stdscr.getmaxyx()

    title = "sarutype"
    safe_addstr(stdscr, 0, (width - len(title)) // 2, title,
                curses.color_pair(C_TITLE) | curses.A_BOLD)

    for row_offset, (line_text, char_offset) in enumerate(lines):
        row = start_row + row_offset
        if row >= height - 1:
            break

        for col_offset, ch in enumerate(line_text):
            target_idx = char_offset + col_offset
            col = margin + col_offset

            if target_idx < len(typed):
                if typed[target_idx] == ch:
                    attr = curses.color_pair(C_CORRECT)
                else:
                    attr = curses.color_pair(C_WRONG) | curses.A_BOLD
            elif target_idx == len(typed):
                attr = curses.color_pair(C_CURSOR) | curses.A_UNDERLINE
            else:
                attr = curses.color_pair(C_DIM)

            safe_addstr(stdscr, row, col, ch, attr)

        # Cursor sitting at the inter-line space (not displayed, but must be typed)
        space_idx = char_offset + len(line_text)
        if space_idx < len(target) and space_idx == len(typed):
            safe_addstr(stdscr, row, margin + len(line_text), "·",
                        curses.color_pair(C_CURSOR) | curses.A_UNDERLINE)

    stats_row = start_row + len(lines) + 1
    if elapsed is not None and elapsed > 0 and stats_row < height - 1:
        correct = sum(1 for a, b in zip(typed, target) if a == b)
        wpm = (correct / 5) / (elapsed / 60)
        progress = f"{len(typed)}/{len(target)}"
        stats = f"  {wpm:.0f} wpm  |  {elapsed:.1f}s  |  {progress} chars"
        safe_addstr(stdscr, stats_row, 0, stats, curses.color_pair(C_PENDING))

    hint_row = stats_row + 1
    if hint_row < height - 1:
        safe_addstr(stdscr, hint_row, margin,
                    "Tab: restart  |  ESC: quit",
                    curses.color_pair(C_DIM))


def show_results(stdscr, target: str, typed: str, elapsed: float) -> bool:
    stdscr.clear()
    height, width = stdscr.getmaxyx()

    correct = sum(1 for a, b in zip(typed, target) if a == b)
    total = len(typed)
    wpm = (correct / 5) / (elapsed / 60) if elapsed > 0 else 0.0
    accuracy = (correct / total * 100) if total > 0 else 0.0

    # Accuracy color: green >= 95%, yellow >= 80%, red < 80%
    if accuracy >= 95:
        acc_color = curses.color_pair(C_CORRECT) | curses.A_BOLD
    elif accuracy >= 80:
        acc_color = curses.color_pair(C_HIGHLIGHT) | curses.A_BOLD
    else:
        acc_color = curses.color_pair(C_WRONG) | curses.A_BOLD

    wpm_color = curses.color_pair(C_CORRECT) | curses.A_BOLD

    rows = [
        ("RESULTS", curses.color_pair(C_TITLE) | curses.A_BOLD),
        ("", 0),
        (f"WPM       {wpm:>7.1f}", wpm_color),
        (f"Accuracy  {accuracy:>6.1f}%", acc_color),
        (f"Time      {elapsed:>6.1f}s", curses.color_pair(C_PENDING)),
        (f"Chars     {correct:>4}/{total}", curses.color_pair(C_PENDING)),
        ("", 0),
        ("Tab: restart  |  ESC: quit", curses.color_pair(C_DIM)),
    ]

    box_width = 30
    start_row = max(1, height // 2 - len(rows) // 2)
    start_col = max(0, (width - box_width) // 2)

    # Draw a simple border
    border_top = "┌" + "─" * (box_width - 2) + "┐"
    border_bot = "└" + "─" * (box_width - 2) + "┘"
    safe_addstr(stdscr, start_row - 1, start_col, border_top, curses.color_pair(C_DIM))

    for i, (text, attr) in enumerate(rows):
        col = start_col + max(0, (box_width - len(text)) // 2)
        safe_addstr(stdscr, start_row + i, col, text, attr)

    safe_addstr(stdscr, start_row + len(rows), start_col, border_bot, curses.color_pair(C_DIM))

    stdscr.refresh()

    while True:
        key = stdscr.getch()
        if key == 27:
            return False
        if key == 9:
            return True


def run_test(stdscr) -> bool:
    curses.curs_set(0)
    setup_colors()

    target = generate_text(WORD_COUNT)
    typed = ""
    start_time: float | None = None

    height, width = stdscr.getmaxyx()
    margin = max(2, (width - min(72, width - 4)) // 2)
    text_width = width - margin * 2
    lines = make_lines(target, text_width)
    start_row = max(2, height // 2 - len(lines))

    while True:
        stdscr.clear()
        elapsed = (time.time() - start_time) if start_time is not None else None
        render(stdscr, target, typed, lines, start_row, margin, elapsed)
        stdscr.refresh()

        if len(typed) >= len(target):
            final_elapsed = (time.time() - start_time) if start_time else 0.0
            return show_results(stdscr, target, typed, final_elapsed)

        key = stdscr.getch()

        if key == 27:  # ESC
            return False
        elif key == 9:  # Tab — restart
            return True
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            typed = typed[:-1]
        elif 32 <= key <= 126:
            if start_time is None:
                start_time = time.time()
            typed += chr(key)


def main() -> None:
    try:
        restart = True
        while restart:
            restart = curses.wrapper(run_test)
    except KeyboardInterrupt:
        pass
    print("Thanks for using sarutype!")


if __name__ == "__main__":
    main()
