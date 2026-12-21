from resizing import centered
from libqtile import layout, qtile


class Accordion(layout.Max):
    """Show only the active client, with a marker on each occupied side."""

    def clone(self, group):
        clone = super().clone(group)
        clone.markers = {}
        return clone

    def hide(self):
        for win, drawer in getattr(self, "markers", {}).values():
            win.kill()
            drawer.finalize()
        self.markers = {}

    def finalize(self):
        self.hide()
        super().finalize()

    def remove(self, client):
        self.hide()
        return super().remove(client)

    rail_width = 12
    target_height = 216

    def marker(self, side, visible, x, y):
        width, height = self.rail_width, self.target_height
        if not visible:
            if side in self.markers:
                self.markers[side][0].hide()
            return
        if side not in self.markers:
            win = qtile.core.create_internal(x, y, width, height)
            drawer = win.create_drawer(width, height)
            hovered = False

            def paint():
                drawer.clear("#24283b" if hovered else "#16161e")
                ctx = drawer.ctx
                ctx.save()
                ctx.translate(width / 2, height / 2)
                drawer.set_source_rgb(self.border_focus)
                ctx.set_line_cap(1)
                ctx.set_line_join(1)
                ctx.set_line_width(5 if hovered else 4)
                for sign in (-1, 1):
                    ctx.move_to(0, sign * 12)
                    ctx.line_to(0, sign * 88.5)
                ctx.stroke()
                direction = -1 if side == "left" else 1
                drawer.set_source_rgb("#e0e7ff" if hovered else "#abc5ff")
                ctx.set_line_width(2.4)
                ctx.move_to(-2.5 * direction, -5)
                ctx.line_to(2.5 * direction, 0)
                ctx.line_to(-2.5 * direction, 5)
                ctx.stroke()
                ctx.restore()
                drawer.draw()

            def hover(value):
                nonlocal hovered
                hovered = value
                paint()

            def click(x, y, button):
                if button == 1:
                    (self.up if side == "left" else self.down)()

            win.process_window_expose = paint
            win.process_pointer_enter = lambda x, y: hover(True)
            win.process_pointer_leave = lambda x, y: hover(False)
            win.process_button_click = click
            self.markers[side] = win, drawer
        win, _ = self.markers[side]
        win.place(x, y, width, height, 0, None)
        win.unhide()
        win.process_window_expose()

    def configure(self, client, screen_rect):
        if client is not self.clients.current_client:
            client.hide()
            return
        area = centered(client, screen_rect)
        if len(self.clients.clients) == 1:
            self.hide()
            client.place(area.x, area.y, area.width, area.height, 0, None)
            client.unhide()
            return
        index = self.clients.current_index
        left = index > 0
        right = index < len(self.clients.clients) - 1
        self.margin = [4, self.rail_width if right else 4, 4, self.rail_width if left else 4]
        super().configure(client, area)
        y = screen_rect.y + (screen_rect.height - self.target_height) // 2
        self.marker("left", left, screen_rect.x, y)
        self.marker("right", right, screen_rect.x + screen_rect.width - self.rail_width, y)
