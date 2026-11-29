#!/usr/bin/python
from itertools import islice
from pathlib import Path
import shutil
import subprocess
import threading
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
from gi.repository import Gdk, Gio, GLib, Gtk
from diskscope_scan import part_label, GIB, HOME, display_path, scan, size


class Popup(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title='DiskScope', default_width=350, default_height=640)
        self.groups = {}
        css = Gtk.CssProvider()
        css.load_from_path(str(Path(__file__).with_name('popup.css')))
        Gtk.StyleContext.add_provider_for_display(self.get_display(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_decorated(False)
        self.add_css_class('diskscope')
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        body.add_css_class('panel')
        self.set_child(body)
        header = Gtk.Box(spacing=5)
        handle = Gtk.WindowHandle()
        body.append(header)
        header.append(Gtk.Image.new_from_icon_name('drive-harddisk-symbolic'))
        title = Gtk.Label(label='DiskScope', xalign=0, hexpand=True)
        title.add_css_class('title')
        handle.set_cursor_from_name('grab')
        handle.set_child(title)
        handle.set_hexpand(True)
        header.append(handle)
        self.refresh = Gtk.Button(icon_name='view-refresh-symbolic', tooltip_text='Refresh')
        close = Gtk.Button(icon_name='window-close-symbolic', tooltip_text='Close')
        for button in (self.refresh, close):
            button.add_css_class('tool')
            header.append(button)
        close.connect('clicked', lambda *_: app.quit())
        self.refresh.connect('clicked', self.start)
        cards = Gtk.Box(spacing=8, homogeneous=True)
        cards.set_vexpand(False)
        cards.set_valign(Gtk.Align.START)
        cards.set_margin_top(12)
        body.append(cards)
        self.cards = []
        for name,path in [('System','/'),('Home',HOME)]:
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            card.add_css_class('summary')
            cards.append(card)
            caption = Gtk.Label(label=name,xalign=0)
            percent = Gtk.Label(xalign=0)
            percent.add_css_class('percent')
            usage = Gtk.Label(xalign=0,valign=Gtk.Align.END,vexpand=True)
            for label in (caption, percent, usage):
                card.append(label)
            self.cards.append((percent,usage,path))
        self.query = Gtk.SearchEntry(placeholder_text='Search applications…')
        self.query.add_css_class('storage-search')
        self.query.set_margin_top(12)
        self.query.set_margin_bottom(8)
        body.append(self.query)
        controls = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=6)
        self.sort = Gtk.DropDown.new_from_strings(['Largest first','Smallest first','Name'])
        self.all = Gtk.CheckButton(label='Show all sizes')
        controls.append(self.sort)
        controls.append(self.all)
        popover = Gtk.Popover()
        popover.set_child(controls)
        self.scroll = Gtk.ScrolledWindow(vexpand=True)
        self.scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        body.append(self.scroll)
        self.status = Gtk.Label(label='')
        body.append(self.status)
        body.append(Gtk.Separator())
        footer = Gtk.MenuButton(label='☕  Yappuccino · 100 GiB scale',tooltip_text='Sort and filter storage')
        footer.set_always_show_arrow(False)
        footer.set_popover(popover)
        footer.add_css_class('footer')
        body.append(footer)
        self.query.connect('search-changed', self.render)
        self.sort.connect('notify::selected', self.render)
        self.all.connect('toggled', self.render)
        keys = Gtk.EventControllerKey()
        keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        keys.connect('key-pressed',self.key)
        self.add_controller(keys)
        self.start()

    def key(self, controller, key, code, state):
        if key == Gdk.KEY_Escape:
            self.close()
            return True
        return False

    def start(self,*args):
        for percent,usage,path in self.cards:
            total,used,_ = shutil.disk_usage(path)
            percent.set_text(f'{used/total:.0%}')
            usage.set_text(f'{used/GIB:.1f} / {total/GIB:.0f} GiB')
        self.refresh.set_sensitive(False)
        self.status.set_visible(True)
        self.status.set_text('Scanning…')
        def work():
            try:
                result = scan()
            except OSError as exc:
                result = {}, str(exc)
            GLib.idle_add(self.loaded,*result)
        threading.Thread(target=work,daemon=True).start()

    def loaded(self, groups, message):
        self.groups = groups
        self.status.set_text(message)
        self.status.set_visible(bool(message))
        self.refresh.set_sensitive(True)
        self.render()

    def render(self,*args):
        rows = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=0)
        query = self.query.get_text().casefold()
        items = [(name,sum(n for _,n in parts),parts) for name,parts in self.groups.items() if query in name.casefold()]
        mode = self.sort.get_selected()
        items.sort(key=lambda item:item[0].casefold() if mode==2 else item[1],reverse=mode==0)
        for name,n,parts in items:
            if not self.all.get_active() and n<10*1024**2:
                continue
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=4)
            card.add_css_class('storage')
            rows.append(card)
            toggle = Gtk.ToggleButton(tooltip_text=name)
            toggle.add_css_class('rowbutton')
            line = Gtk.Box(spacing=7)
            icons = {'Steam':'input-gaming-symbolic','Firefox':'web-browser-symbolic','Documents':'folder-documents-symbolic',
                     'Discord':'user-available-symbolic','Lunar Client':'weather-clear-night-symbolic',
                     'VS Code':'applications-engineering-symbolic','Downloads':'folder-download-symbolic'}
            display = name.removeprefix('Personal · ')
            line.append(Gtk.Image.new_from_icon_name(icons.get(display,'folder-symbolic')))
            line.append(Gtk.Label(label=display,xalign=0,hexpand=True,ellipsize=3))
            amount = Gtk.Label(label=size(n).replace('.0 GiB',' GiB'))
            amount.add_css_class('amount')
            line.append(amount)
            arrow = Gtk.Image.new_from_icon_name('pan-end-symbolic')
            arrow.set_pixel_size(12)
            arrow.add_css_class('disclosure')
            toggle.connect('toggled', lambda button, icon=arrow: icon.set_from_icon_name(
                'pan-down-symbolic' if button.get_active() else 'pan-end-symbolic'))
            line.append(arrow)
            content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
            content.append(line)
            content.append(Gtk.ProgressBar(fraction=min(1,n/(100*GIB)),hexpand=True))
            toggle.set_child(content)
            card.append(toggle)
            details = Gtk.Box(orientation=Gtk.Orientation.VERTICAL,visible=False)
            toggle.bind_property('active',details,'visible',0)
            details.add_css_class('breakdown')
            entries = iter(sorted(parts, key=lambda part: part[1], reverse=True))
            toggle.connect('toggled', self.expand, details, entries, name)
            card.append(details)
        self.scroll.set_child(rows)
        self.scroll.get_vadjustment().set_value(0)

    def expand(self, toggle, details, entries, name):
        if toggle.get_active() and details.get_first_child() is None:
            self.append_page(details, entries, name)

    def append_page(self, details, entries, name):
        batch = list(islice(entries, 50))
        for path,count in batch:
            btn = Gtk.Button(tooltip_text=display_path(path))
            btn.add_css_class('path')
            path_line = Gtk.Box(spacing=6)
            path_line.append(Gtk.Image.new_from_icon_name('folder-open-symbolic'))
            path_line.append(Gtk.Label(label=part_label(name,path),xalign=0,hexpand=True,ellipsize=2))
            path_line.append(Gtk.Label(label=size(count)))
            btn.set_child(path_line)
            btn.connect('clicked',lambda _,p=path: subprocess.Popen(['nautilus',str(p if p.is_dir() else p.parent)]))
            details.append(btn)
        if len(batch) == 50:
            more = Gtk.Button(label='Show more')
            def advance(button):
                details.remove(button)
                self.append_page(details, entries, name)
            more.connect('clicked', advance)
            details.append(more)


if __name__=='__main__':
    GLib.set_prgname('local.yappuccino.DiskScope')
    Path('/proc/self/comm').write_text('diskscope')
    app = Gtk.Application(application_id='local.yappuccino.DiskScope')
    def activate(app):
        win = app.get_active_window() or Popup(app)
        win.present()
    app.connect('activate',activate)
    app.run(None)
