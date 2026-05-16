# sarutype

A terminal typing speed test inspired by [Monkeytype](https://monkeytype.com), built with Python and `curses` — no external dependencies.

## Features

- Real-time WPM display as you type
- Color-coded feedback: green (correct), red (wrong), yellow (cursor)
- Results screen with WPM, accuracy, time, and character count
- Tab to restart, ESC to quit, Backspace to correct

## Installation

**With uv (recommended):**

```sh
uv pip install -e .
```

**With pip:**

```sh
pip install -e .
```

## Usage

```sh
sarutype
```

Or run directly:

```sh
python sarutype.py
```

## Controls

| Key       | Action  |
|-----------|---------|
| Any key   | Start typing |
| Backspace | Delete last character |
| Tab       | Restart test |
| ESC       | Quit |

## Requirements

- Python 3.10+
- A terminal that supports `curses` (Linux, macOS)
