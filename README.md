# XIAO — Desktop Pet (Digital Avatar)

> A transparent always-on-top desktop pet built with PyQt5: an AI cartoon avatar with 4 expressions. Draggable, floaty, bouncy.

## In one sentence

Keep an "AI digital avatar" on your desktop: transparent and frameless, always on top, draggable with the mouse, bounces on click, gently floats while idle, and right-click switches between 4 expressions.

## Features

- **Transparent floating window**: frameless, always on top, hidden from the taskbar
- **Mouse interaction**: drag it anywhere; single click makes it bounce
- **Idle floating**: drifts up and down softly, like it's breathing
- **4 expressions**: smile / happy / surprised / sleepy, switchable any time via right-click
- **Auto-start**: `autostart-on.ps1` creates a Windows startup shortcut in one step (`stop-autostart.bat` removes it)

## Tech stack

- Python + PyQt5 (`Qt.FramelessWindowHint` + `WA_TranslucentBackground` for the transparent always-on-top window)

## Structure

```
├── pet.py              # main program (float / bounce / drag / right-click menu logic)
├── smile.png           # the 4 expression images (transparent PNGs)
├── happy.png
├── surprised.png
├── sleepy.png
├── start-pet.bat       # double-click to launch
├── autostart-on.ps1    # create the auto-start shortcut
└── stop-autostart.bat  # remove the auto-start shortcut
```

## How to run

```bash
# install the dependency (requires Python 3)
pip install pyqt5

# run
python pet.py
# or double-click start-pet.bat
```

## Design details

- **Feet stay put when switching expressions**: remember the "bottom-edge midpoint" before the switch, recalculate the position after the new image loads, so the pet doesn't jump around
- **Transparent areas don't grab the mouse**: `pixmap.mask()` provides pixel-level masking, so clicking empty space never drags it by accident
- **Extensible**: to add a new expression, drop a transparent PNG into the folder and add one line to the `EXPRESSIONS` list in `pet.py`

## Possible improvements

- More expressions and actions (voice interaction, weather/schedule reminders)
- Hook up an LLM to make it a "chatting avatar" (with TTS/ASR)
- Cross-platform (currently Windows-only)
