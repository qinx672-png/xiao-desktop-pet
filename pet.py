# -*- coding: utf-8 -*-
"""
秦肖的桌面宠物「数字分身」· 第二版（AI 卡通形象版）

能做什么：
  - 透明悬浮窗，始终置顶在桌面最上层
  - 鼠标按住可拖拽到任意位置
  - 待机上下轻微漂浮
  - 单击弹跳
  - 右键菜单：切换表情（微笑/开心/惊讶/犯困）、跳一下、退出

怎么运行：
  1) 命令行：python pet.py
  2) 双击同目录下的「启动宠物.bat」

以后想加新表情：把新的透明 PNG 放进本文件夹，再在下面 EXPRESSIONS 里加一行即可。
想改大小：改 PET_HEIGHT 的数值。
"""
import sys
import os
import math
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QApplication, QLabel, QMenu

# ---------- 可调参数 ----------
PET_HEIGHT = 260      # 宠物显示高度（像素）
FLOAT_RANGE = 6       # 漂浮上下幅度（像素）
FLOAT_STEP = 0.12     # 漂浮速度
BOUNCE_H = 40         # 单击弹跳高度（像素）

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 表情列表：(菜单显示名, 文件名)
EXPRESSIONS = [
    ("微笑", "形象-微笑.png"),
    ("开心", "形象-开心.png"),
    ("惊讶", "形象-惊讶.png"),
    ("犯困", "形象-犯困.png"),
]


class Pet(QLabel):
    def __init__(self, exprs, default_name):
        super().__init__()
        self.exprs = exprs          # {名字: QPixmap}
        self.current = None

        # 无边框 + 置顶 + 不占任务栏
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self.home = QPoint(0, 0)
        self._press = QPoint()
        self._drag_offset = QPoint()
        self._dragged = False
        self._float_t = 0.0
        self._bounce_i = 0

        # 待机漂浮
        self.float_timer = QTimer(self)
        self.float_timer.timeout.connect(self._float)
        self.float_timer.start(50)

        # 单击弹跳
        self.bounce_timer = QTimer(self)
        self.bounce_timer.timeout.connect(self._bounce)

        # 右键菜单
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)

        self.set_expr(default_name)

    # ---- 切换表情 ----
    def set_expr(self, name):
        if name not in self.exprs:
            return
        # 记住当前「底边中点」，切换后让脚底位置不变（避免跳来跳去）
        cx = self.x() + self.width() // 2
        bottom = self.y() + self.height()
        pix = self.exprs[name]
        self.setPixmap(pix)
        self.resize(pix.size())
        mask = pix.mask()
        if mask is not None:
            self.setMask(mask)      # 透明部分不拦截鼠标
        self.move(cx - self.width() // 2, bottom - self.height())
        self.home = self.pos()
        self.current = name

    # ---- 待机漂浮 ----
    def _float(self):
        if self._drag_offset.isNull() and not self.bounce_timer.isActive():
            self._float_t += FLOAT_STEP
            dy = int(math.sin(self._float_t) * FLOAT_RANGE)
            self.move(self.home.x(), self.home.y() + dy)

    # ---- 单击弹跳 ----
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

    # ---- 鼠标交互 ----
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

    # ---- 右键菜单 ----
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
    """加载所有表情图，等比缩放到指定高度"""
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
        print("[错误] 没找到任何表情图，请确认", BASE_DIR, "下有 形象-*.png")
        return 1

    pet = Pet(exprs, default_name=EXPRESSIONS[0][0])

    # 初始放屏幕右下角
    screen = app.primaryScreen().availableGeometry()
    x = screen.right() - pet.width() - 40
    y = screen.bottom() - pet.height() - 40
    pet.move(x, y)
    pet.home = pet.pos()
    pet.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
