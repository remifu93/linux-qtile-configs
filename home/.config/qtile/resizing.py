from libqtile import layout
from libqtile.config import ScreenRect


def centered(client, rect):
    step = getattr(client, "_qtile_inset", 0)
    x, y = rect.width * step // 40, rect.height * step // 40
    return ScreenRect(rect.x + x, rect.y + y, rect.width - 2*x, rect.height - 2*y)


class Max(layout.Max):
    def configure(self, client, screen_rect):
        super().configure(client, centered(client, screen_rect))


class Columns(layout.Columns):
    def configure(self, client, screen_rect):
        if len(self.columns) == 1 and (len(self.cc) == 1 or not self.cc.split):
            screen_rect = centered(client, screen_rect)
        super().configure(client, screen_rect)

    def redistribute(self, change):
        col = self.cc
        if len(self.columns) > 1:
            other = self.columns[self.current + 1 if self.current == 0 else self.current - 1]
            amount = min(other.width - 20, max(20 - col.width, change * self.grow_amount))
            col.width += amount
            other.width -= amount
        elif col.split and len(col) > 1:
            other = col[1 if col.current == 0 else col.current - 1]
            amount = min(col.heights[other] - 20,
                         max(20 - col.heights[col.cw], change * self.grow_amount))
            col.heights[col.cw] += amount
            col.heights[other] -= amount
        else:
            return False
        return True


def resize(qtile, change):
    win, screen = qtile.current_window, qtile.current_screen
    if not win or win.fullscreen:
        return
    if win.floating:
        width = min(screen.dwidth - 2*win.borderwidth, max(180, win.width + change*80))
        height = min(screen.dheight - 2*win.borderwidth, max(100, win.height + change*48))
        x = max(screen.dx, min(win.x + (win.width-width)//2,
                              screen.dx + screen.dwidth - width - 2*win.borderwidth))
        y = max(screen.dy, min(win.y + (win.height-height)//2,
                              screen.dy + screen.dheight - height - 2*win.borderwidth))
        win.set_size_floating(width, height)
        win.set_position_floating(x, y)
        return
    current = qtile.current_layout
    if not isinstance(current, Columns) or not current.redistribute(change):
        win._qtile_inset = min(12, max(0, getattr(win, "_qtile_inset", 0) - change))
    qtile.current_group.layout_all()
