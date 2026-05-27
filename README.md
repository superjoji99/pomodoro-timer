# Pomodoro Timer

A desktop Pomodoro timer built with Python and Tkinter.

## Features

- 25-minute work sessions with 5-minute short breaks and 15-minute long breaks
- Visual countdown ring with phase color coding
- Session progress dots (4 sessions before a long break)
- Daily session count saved to `~/.pomodoro_stats.json`
- Audio beep on phase transitions (Windows)

## Requirements

- Python 3.8+
- No external dependencies (uses stdlib only)

## Usage

```bash
python pomodoro.py
```

## Build (Windows executable)

```bash
pip install pyinstaller
pyinstaller PomodoroTimer.spec
```

The `.exe` will be output to `dist/PomodoroTimer.exe`.
