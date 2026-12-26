"""Reserve a header above a child PTY using VT scrolling margins."""
import fcntl
import os
import pty
import re
import select
import shutil
import errno
import struct
import termios
import time
import tty


def shrink(face, height):
    width = 2 * round(len(face[0]) * height / 80)
    return [[face[int((y+.5)*len(face)/height)][int((x+.5)*len(face[0])/width)]
             for x in range(width)] for y in range(height)]


def draw(face, top, cols, line):
    left = max(1, 1+(cols-len(face[0])//2)//2)
    return ''.join(f'\033[{top+y//4};{left}H'+line(y, face)
                   for y in range(0, len(face), 4))


def dock(face, top, cols, line):
    for i in range(1, 19):
        t = i / 18
        t = t*t*(3-2*t)
        small = shrink(face, round(41-25*t))
        print('\033[H\033[J'+draw(small, round(top+(1-top)*t), cols, line),
              end='', flush=True)
        time.sleep(1/30)
    return small


# The child CLI owns the lower region. Keep alternate-screen switches and whole
# screen erases local to it, including CSI sequences split across reads.
CSI = re.compile(rb'\x1b\[([0-?]*)([ -/]*)([@-~])')
PARTIAL = re.compile(rb'\x1b(?:\[[0-?]*[ -/]*)?\Z')


def filter_output(data, top, bottom):
    def replace(match):
        params, intermediate, command = match.groups()
        if intermediate:
            return match[0]
        if command in (b'h', b'l') and params in (b'?1049', b'?1047', b'?47'):
            return b'\033[H\033[J'
        if command == b'J' and params in (b'2', b'3'):
            return b'\0337\033[H\033[J\0338' if params == b'2' else b''
        if command == b'r' and re.fullmatch(rb'[0-9]{0,5}(?:;[0-9]{0,5})?', params):
            first, _, last = params.partition(b';')
            start = top + max(1, int(first or 1)) - 1
            end = min(bottom, top + int(last or 0) - 1) if int(last or 0) else bottom
            # DECSTBM uses physical coordinates even in origin mode.
            return f'\033[{start};{end}r'.encode()
        return match[0]
    tail = PARTIAL.search(data)
    end = tail.start() if tail else len(data)
    return CSI.sub(replace, data[:end]), data[end:]


def write_all(fd, data):
    while data:
        data = data[os.write(fd, data):]


def run(header, line, command):
    def layout():
        cols, rows = shutil.get_terminal_size()
        top = 5 if rows >= 13 and cols > len(header[0])//2 else 1
        return cols, rows, top

    cols, rows, top = layout()
    saved = termios.tcgetattr(0)
    pid, master = pty.fork()
    if not pid:
        try:
            fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack('HHHH', rows-top+1, cols, 0, 0))
            os.execvp(command[0], command)
        except OSError as exc:
            os.write(2, str(exc).encode())
            os._exit(127)

    def paint():
        banner = draw(header, 1, cols, line) if top > 1 else ''
        write_all(1, ('\033[?6l\033[r\033[H\033[J'+banner+
                      f'\033[{top};{rows}r\033[?6h\033[?25h').encode())

    pending = b''
    try:
        tty.setraw(0)
        paint()
        while True:
            ready, _, _ = select.select([0, master], [], [], .15)
            size = layout()
            if size != (cols, rows, top):
                cols, rows, top = size
                paint()
                fcntl.ioctl(master, termios.TIOCSWINSZ,
                            struct.pack('HHHH', rows-top+1, cols, 0, 0))
            if master in ready:
                try:
                    data = os.read(master, 65536)
                except OSError as exc:
                    if exc.errno != errno.EIO:
                        raise
                    break
                if not data:
                    break
                output, pending = filter_output(pending+data, top, rows)
                write_all(1, output)
            if 0 in ready:
                data = os.read(0, 4096)
                if not data:
                    break
                write_all(master, data)
    finally:
        os.close(master)
        termios.tcsetattr(0, termios.TCSADRAIN, saved)
        write_all(1, b'\033[?6l\033[r\033[?2004l')
    _, status = os.waitpid(pid, 0)
    return os.waitstatus_to_exitcode(status)
