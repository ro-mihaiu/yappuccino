#!/usr/bin/python
import os
import re
import struct
import subprocess
import sys
from pathlib import Path
from collections import defaultdict
HOME = Path.home()
GIB = 1024**3


def display_path(path):
    if path.is_relative_to(HOME):
        return str(Path("~") / path.relative_to(HOME))
    return str(path)


def size(n):
    return f'{n/GIB:.1f} GiB' if n >= GIB else f'{n/1024**2:.1f} MiB'

def roots(folder):
    containers = {'.local','.local/share','.config','.cache','.local/state',
                  'Apps','Applications','github','.local/share/Steam/steamapps/common','.local/share/Steam',
                  '.local/share/Steam/steamapps'}
    try:
        children = sorted(folder.iterdir())
    except OSError:
        return
    for path in children:
        if str(path.relative_to(HOME)) in containers and not path.is_symlink():
            yield from roots(path)
        else:
            yield path

def steam_types(cache):
    """Read the common/type field of indexed Valve appinfo (version 41)."""
    types = {}
    try:
        data = cache.read_bytes()
        if data[:4] != bytes.fromhex('29445607'):
            return types
        end, = struct.unpack_from('<Q', data, 8)
        keys = data[end+4:].split(b'\0')
        common = b'\0' + struct.pack('<I', keys.index(b'common'))
        type_key = b'\1' + struct.pack('<I', keys.index(b'type'))
        pos = 16
        while pos+8 <= end:
            appid, length = struct.unpack_from('<II', data, pos)
            if not appid or not length or pos+8+length > end:
                break
            record = data[pos+68:pos+8+length]
            start = record.find(common)
            if start >= 0:
                cursor = start + len(common)
                while cursor+5 <= len(record):
                    tag = record[cursor:cursor+5]
                    if tag[0] != 1:
                        break
                    stop = record.index(b'\0', cursor+5)
                    if tag == type_key:
                        types[str(appid)] = record[cursor+5:stop].decode().casefold()
                        break
                    cursor = stop+1
            pos += 8+length
    except (OSError, ValueError, struct.error):
        pass
    return types


def steam_installs(steam):
    types = steam_types(steam/'appcache/appinfo.vdf')
    apps = steam/'steamapps'
    labels = {}
    for manifest in apps.glob('appmanifest_*.acf'):
        try:
            fields = dict(re.findall(r'"(appid|name|installdir)"\s+"([^"]+)"', manifest.read_text()))
            directory = fields['installdir']
            if Path(directory).name != directory or directory in ('.','..'):
                continue
            path = apps/'common'/directory
            if path.is_dir():
                kind = types.get(fields['appid'])
                prefix = {'game':'Steam game', 'tool':'Steam tool'}.get(kind,'Steam app')
                labels[path] = prefix+' · '+fields['name']
        except (KeyError, OSError, UnicodeError):
            continue
    return labels


def part_label(group, path):
    if group == 'Packages':
        # Pacman directory names end in -pkgver-pkgrel.
        return path.name.rsplit('-', 2)[0]
    return display_path(path)


def scan():
    groups = defaultdict(list)
    steam = HOME/'.local/share/Steam'
    installs = steam_installs(steam)
    paths = list(roots(HOME))
    aliases = dict(mozilla='Firefox', firefox='Firefox', vscode='VS Code', code='VS Code',
                   vencord='Discord', lunarclient='Lunar Client', npm='Node.js', fnm='Node.js')
    proc = subprocess.run(['du','-sxB1','--null','--files0-from=-'],
        input=b''.join(os.fsencode(p)+b'\0' for p in paths), capture_output=True)
    for record in proc.stdout.split(b'\0'):
        if not record: continue
        count, raw = record.split(b'\t',1)
        p = Path(os.fsdecode(raw))
        key = p.name.lstrip('.').casefold()
        name = aliases.get(key,p.name.lstrip('.'))
        if p in installs:
            name = installs[p]
        elif p.is_relative_to(steam):
            name = 'Steam'
        elif p.parent == HOME/'github': name='Project · '+p.name
        elif p.suffix.lower()=='.appimage': name='AppImage · '+p.stem
        elif p.parent==HOME and not p.name.startswith('.'): name='Personal · '+name
        groups[name].append((p,int(count)))
    for desc in Path('/var/lib/pacman/local').glob('*/desc'):
        try:
            fields=dict(x.split('\n',1) for x in desc.read_text().strip().split('\n\n') if '\n' in x)
            groups['Packages'].append((desc.parent,int(fields['%SIZE%'])))
        except (OSError,ValueError,KeyError): pass
    return dict(groups), 'Some paths inaccessible' if proc.returncode else ''
