# -*- coding: utf-8 -*-
"""
Qin Xiao's desktop pet "digital avatar" - version 2 (AI cartoon avatar edition)

What it does:
  - Transparent floating window, always on top of the desktop
  - Drag anywhere with the mouse
  - Gently floats up and down while idle
  - Bounces on single click
  - Right-click menu: switch expression (smile / happy / surprised / sleepy), jump, quit

How to run:
  1) Command line: python pet.py
  2) Double-click start-pet.bat in the same folder

To add a new expression later: drop a transparent PNG into this folder and add one line to EXPRESSIONS below.
To change the size: edit the PET_HEIGHT value.
"""
import sys
import os
import math
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QApplication, QLabel, QMenu

# ---------- Tunable parameters ----------
PET_HEIGHT = 260      # display height of the pet (pixels)
FLOAT_RANGE = 6       # idle float amplitude (pixels)
FLOAT_STEP = 0.12     # float speed
BOUNCE_H = 40         # single-click bounce height (pixels)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Expression list: (menu display name, image filename)
EXPRESSIONS = [
    ("微笑", "smile.png"),
    ("开心", "happy.png"),
    ("惊讶", "surprised.png"),
    ("犯困", "sleepy.png"),
]


class Pet(QLabel):
    def __init__(self, exprs, default_name):
        super().__init__()
        self.exprs = exprs          # {name: QPixmap}
        self.current = None

        # Frameless + always-on-top + hidden from the taskbar
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self.home = QPoint(0, 0)
        self._press = QPoint()
        self._drag_offset = QPoint()
        self._dragged = False
        self._float_t = 0.0
        self._bounce_i = 0

        # Idle floating
        self.float_timer = QTimer(self)
        self.float_timer.timeout.connect(self._float)
        self.float_timer.start(50)

        # Single-click bounce
        self.bounce_timer = QTimer(self)
        self.bounce_timer.timeout.connect(self._bounce)

        # Right-click menu
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)

        self.set_expr(default_name)

    # ---- Switch expression ----
    def set_expr(self, name):
        if name not in self.exprs:
            return
        # Remember the current "bottom-edge midpoint", keep the feet position fixed after switching
        # (so the pet doesn't jump around)
        cx = self.x() + self.width() // 2
        bottom = self.y() + self.height()
        pix = self.exprs[name]
        self.setPixmap(pix)
        self.resize(pix.size())
        mask = pix.mask()
        if mask is not None:
            self.setMask(mask)      # transparent areas don't intercept mouse events
        self.move(cx - self.width() // 2, bottom - self.height())
        self.home = self.pos()
        self.current = name

    # ---- Idle floating ----
    def _float(self):
        if self._drag_offset.isNull() and not self.bounce_timer.isActive():
            self._float_t += FLOAT_STEP
            dy = int(math.sin(self._float_t) * FLOAT_RANGE)
            self.move(self.home.x(), self.home.y() + dy)

    # ---- Single-click bounce ----
    def _jump(self):
        self.home = self.pos()
        self._bounce_i = 0
        self.bounce_timer.start(30)

    def _bounce(self):
        total = 10
        self._bounce_i += 1
        dy = -int(math.sin(self._bounce_i / total * math.pi) * BOUNCE_H)
        self.move(self.home.x(), self.home.y() + dy)
        if self._bounce_i >= total:
            self.bounce_timer.stop()
            self.move(self.home)

    # ---- Mouse interaction ----
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._press = e.globalPos()
            self._drag_offset = e.globalPos() - self.frameGeometry().topLeft()
            self._dragged = False
            self.float_timer.stop()

    def mouseMoveEvent(self, e):
        if not self._drag_offset.isNull():
            if (e.globalPos() - self._press).manhattanLength() > 6:
                self._dragged = True
            self.move(e.globalPos() - self._drag_offset)
            self.home = self.pos()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag_offset = QPoint()
            self.home = self.pos()
            self.float_timer.start()
            if not self._dragged:
                self._jump()

    # ---- Right-click menu ----
    def _menu(self, pos):
        menu = QMenu(self)
        expr_menu = menu.addMenu("表情")
        act_map = {}
        for name in self.exprs:
            a = expr_menu.addAction(name)
            a.setCheckable(True)
            a.setChecked(name == self.current)
            act_map[a] = name
        jump = menu.addAction("跳一下")
        quit_ = menu.addAction("退出")
        act = menu.exec_(self.mapToGlobal(pos))
        if act in act_map:
            self.set_expr(act_map[act])
        elif act == jump:
            self._jump()
        elif act == quit_:
            QApplication.quit()


def load_expressions():
    """Load all expression images, scaled proportionally to the specified height"""
    exprs = {}
    for name, fname in EXPRESSIONS:
        path = os.path.join(BASE_DIR, fname)
        if os.path.exists(path):
            pix = QPixmap(path)
            if not pix.isNull():
                exprs[name] = pix.scaledToHeight(PET_HEIGHT, Qt.SmoothTransformation)
    return exprs


def main():
    app = QApplication(sys.argv)
    exprs = load_expressions()
    if not exprs:
        print("[错误] 没找到任何表情图，请确认", BASE_DIR, "下有 smile.png 等表情图")
        return 1

    pet = Pet(exprs, default_name=EXPRESSIONS[0][0])

    # Start at the bottom-right corner of the screen
    screen = app.primaryScreen().availableGeometry()
    x = screen.right() - pet.width() - 40
    y = screen.bottom() - pet.height() - 40
    pet.move(x, y)
    pet.home = pet.pos()
    pet.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
