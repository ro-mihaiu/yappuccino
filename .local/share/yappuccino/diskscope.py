#!/usr/bin/python
import os
import shutil
import subprocess
import sys
from pathlib import Path
from collections import defaultdict
from PySide6.QtCore import Qt, QThread, Signal, QRectF
from PySide6.QtGui import QColor, QIcon, QShortcut, QKeySequence
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QCheckBox, QTreeWidget, QTreeWidgetItem,
    QStyledItemDelegate, QAbstractItemView)

from diskscope_scan import part_label, HOME, GIB, display_path, size, scan
ROLE = Qt.ItemDataRole.UserRole

class Scan(QThread):
    ready = Signal(object, str)
    def run(self):
        self.ready.emit(*scan())

class Bars(QStyledItemDelegate):
    def paint(self,painter,opt,index):
        super().paint(painter,opt,index)
        n=index.data(ROLE)
        if n is None: return
        rect=QRectF(opt.rect).adjusted(4,opt.rect.height()-5,-3,-2)
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor('#594036'))
        painter.drawRoundedRect(rect,1.5,1.5)
        rect.setWidth(rect.width()*min(n/(100*GIB),1))
        painter.setBrush(QColor('#DBC4A8'))
        painter.drawRoundedRect(rect,1.5,1.5)
        painter.restore()

class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.groups={}
        self.setWindowTitle('DiskScope')
        self.resize(350,640)
        self.setMinimumSize(300,350)
        layout=QVBoxLayout(self)
        row=QHBoxLayout()
        layout.addLayout(row)
        icon=QLabel()
        icon.setPixmap(QIcon.fromTheme('drive-harddisk').pixmap(18,18))
        row.addWidget(icon)
        title = QLabel('<b>DiskScope</b>')
        title.setCursor(Qt.CursorShape.OpenHandCursor)
        def drag_title(event):
            if event.button() == Qt.MouseButton.LeftButton:
                self.windowHandle().startSystemMove()
        title.mousePressEvent = drag_title
        row.addWidget(title,1)
        self.refresh=QPushButton('↻')
        close=QPushButton('×')
        for button,label in [(self.refresh,'Refresh'),(close,'Close')]:
            button.setAccessibleName(label)
            button.setToolTip(label)
            button.setFixedWidth(32)
            row.addWidget(button)
        close.clicked.connect(self.close)
        QShortcut(QKeySequence('Escape'),self,activated=self.close)
        cards=QHBoxLayout()
        layout.addLayout(cards)
        self.cards=[]
        for title,path in [('System','/'),('Home',HOME)]:
            card=QLabel()
            card.setObjectName('card')
            cards.addWidget(card)
            self.cards.append((card,title,path))
        self.search=QLineEdit(placeholderText='Search storage')
        layout.addWidget(self.search)
        controls=QHBoxLayout()
        layout.addLayout(controls)
        self.sort=QComboBox()
        self.sort.addItems(['Largest first','Smallest first','Name'])
        self.all=QCheckBox('Show all')
        controls.addWidget(self.sort)
        controls.addWidget(self.all)
        self.tree=QTreeWidget()
        self.tree.setColumnCount(2)
        self.tree.setHeaderHidden(True)
        self.tree.header().setStretchLastSection(False)
        from PySide6.QtWidgets import QHeaderView
        self.tree.header().setSectionResizeMode(0,QHeaderView.ResizeMode.Stretch)
        self.tree.setColumnWidth(1,80)
        self.tree.setIndentation(12)
        self.tree.setItemDelegateForColumn(0,Bars(self.tree))
        layout.addWidget(self.tree)
        self.status=QLabel()
        layout.addWidget(self.status)
        layout.addWidget(QLabel('Yappuccino · 100 GiB scale'))
        self.worker=Scan(self)
        self.worker.ready.connect(self.loaded)
        self.worker.finished.connect(lambda:self.refresh.setEnabled(True))
        self.refresh.clicked.connect(self.scan)
        self.sort.currentIndexChanged.connect(self.render)
        self.search.textChanged.connect(self.render)
        self.all.toggled.connect(self.render)
        self.tree.itemDoubleClicked.connect(self.open_path)
        self.scan()
    def open_path(self,item,column):
        if item.parent():
            path=Path(item.data(1,ROLE))
            subprocess.Popen(['nautilus',str(path if path.is_dir() else path.parent)])
    def scan(self):
        for card,title,path in self.cards:
            total,used,_=shutil.disk_usage(path)
            card.setText(f'{title}\n{used/total:.0%} used\n{size(used)}')
        self.refresh.setEnabled(False)
        self.status.setText('Scanning…')
        self.worker.start()
    def loaded(self,groups,message):
        self.groups=groups
        self.status.setText(message)
        self.render()
    def render(self,*args):
        self.tree.clear()
        rows=[(name,sum(n for _,n in parts),parts) for name,parts in self.groups.items()
              if self.search.text().casefold() in name.casefold()]
        mode=self.sort.currentIndex()
        rows.sort(key=lambda r:r[0].casefold() if mode==2 else r[1],reverse=mode==0)
        for name,n,parts in rows:
            if n<10*1024**2 and not self.all.isChecked(): continue
            item=QTreeWidgetItem(self.tree,[name,size(n)])
            item.setIcon(0,QIcon.fromTheme(name.lower(),QIcon.fromTheme('folder')))
            item.setData(0,ROLE,n)
            item.setTextAlignment(1,Qt.AlignmentFlag.AlignRight)
            for p,count in parts:
                sub=QTreeWidgetItem(item,[part_label(name,p),size(count)])
                sub.setToolTip(0,display_path(p))
                sub.setData(1,ROLE,str(p))
        self.tree.scrollToTop()
    def closeEvent(self,event):
        if self.worker.isRunning():
            self.hide()
            self.worker.finished.connect(QApplication.instance().quit)
            event.ignore()
        else: event.accept()

Path('/proc/self/comm').write_text('diskscope')
app=QApplication(sys.argv)
app.setDesktopFileName('diskscope')
app.setStyleSheet('QWidget{background:#211915;color:#F3E8D9} QPushButton,QLineEdit,QComboBox,QLabel#card{background:#342620;border:1px solid #594036;border-radius:7px;padding:5px} QTreeWidget{border:0} QTreeWidget::item{height:30px} QTreeWidget::item:selected{background:#594036} QLineEdit:focus{border-color:#DBC4A8}')
window=Window()
window.show()
sys.exit(app.exec())
