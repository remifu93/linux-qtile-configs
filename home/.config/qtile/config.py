import os
import shutil
import subprocess

from accordion import Accordion
from resizing import Columns, Max, resize
from libqtile import bar, hook, layout, qtile, widget
from libqtile.config import Click, Drag, Group, Key, Match, Screen
from libqtile.lazy import lazy

os.environ.setdefault("QT_STYLE_OVERRIDE", "kvantum")

mod = "mod4"
terminal = "alacritty"
rofi_theme = os.path.expanduser("~/.config/qtile/tokyo-night.rasi")
launcher = f"rofi -show drun -theme {rofi_theme}"


def has_window():
    return qtile.current_window is not None


def reset_sizes(manager):
    """Reset custom insets and restore equal column sizes."""
    for window in manager.current_group.windows:
        if getattr(window, "_qtile_inset", 0):
            window._qtile_inset = 0
    current = manager.current_layout
    if isinstance(current, Columns):
        current.normalize()
    else:
        manager.current_group.layout_all()


keys = [
    Key([mod], "h", lazy.layout.left().when(layout="columns"),
        lazy.layout.up().when(layout="max"),
        lazy.layout.up().when(layout="accordion"), desc="Move focus left"),
    Key([mod], "l", lazy.layout.right().when(layout="columns"),
        lazy.layout.down().when(layout="max"),
        lazy.layout.down().when(layout="accordion"), desc="Move focus right"),
    Key([mod], "j", lazy.layout.down(), desc="Move focus down"),
    Key([mod], "k", lazy.layout.up(), desc="Move focus up"),
    Key([mod, "shift"], "space", lazy.layout.next(), desc="Move window focus to other window"),
    Key([mod, "shift"], "h", lazy.layout.shuffle_left().when(layout="columns", func=has_window), desc="Move window to the left"),
    Key([mod, "shift"], "l", lazy.layout.shuffle_right().when(layout="columns", func=has_window), desc="Move window to the right"),
    Key([mod, "shift"], "j", lazy.layout.shuffle_down().when(layout="columns", func=has_window), desc="Move window down"),
    Key([mod, "shift"], "k", lazy.layout.shuffle_up().when(layout="columns", func=has_window), desc="Move window up"),
    Key([mod, "control"], "h", lazy.layout.grow_left().when(layout="columns", func=has_window), desc="Grow window to the left"),
    Key([mod, "control"], "l", lazy.layout.grow_right().when(layout="columns", func=has_window), desc="Grow window to the right"),
    Key([mod, "control"], "j", lazy.layout.grow_down().when(layout="columns", func=has_window), desc="Grow window down"),
    Key([mod, "control"], "k", lazy.layout.grow_up().when(layout="columns", func=has_window), desc="Grow window up"),
    Key([mod], "n", lazy.function(reset_sizes), desc="Reset all window sizes"),
    Key(
        [mod, "shift"],
        "Return",
        lazy.layout.toggle_split().when(layout="columns", func=has_window),
        desc="Toggle between split and unsplit sides of stack",
    ),
    Key([mod], "Return", lazy.spawn(terminal), desc="Launch terminal"),
    Key([mod], "comma", lazy.prev_layout(), desc="Previous layout"),
    Key([mod], "w", lazy.window.kill().when(func=has_window), desc="Kill focused window"),
    Key(
        [mod],
        "f",
        lazy.window.toggle_fullscreen().when(func=has_window),
        desc="Toggle fullscreen on the focused window",
    ),
    Key([mod], "t", lazy.window.toggle_floating().when(func=has_window), desc="Toggle floating on the focused window"),
    Key([mod, "control"], "r", lazy.reload_config(), desc="Reload the config"),
    Key([mod, "control"], "q", lazy.shutdown(), desc="Shutdown Qtile"),
    Key([mod], "r", lazy.spawn(f"rofi -show run -theme {rofi_theme}"), desc="Run command"),
    Key([mod], "space", lazy.spawn(launcher), desc="Open applications"),
    Key(["control"], "space", lazy.spawn(launcher), desc="Run rofi"),
]

for key, change in (("equal", 1), ("KP_Add", 1), ("minus", -1), ("KP_Subtract", -1)):
    keys.append(Key([mod], key, lazy.function(resize, change), desc="Resize window"))
keys.append(Key([mod, "shift"], "equal", lazy.function(resize, 1), desc="Enlarge window"))

for vt in range(1, 8):
    keys.append(
        Key(
            ["control", "mod1"],
            f"f{vt}",
            lazy.core.change_vt(vt).when(func=lambda: qtile.core.name == "wayland"),
            desc=f"Switch to VT{vt}",
        )
    )

groups = [Group(i) for i in "123456789"]

for i in groups:
    keys.extend(
        [
            Key(
                [mod],
                i.name,
                lazy.group[i.name].toscreen(),
                desc=f"Switch to group {i.name}",
            ),
            Key(
                [mod, "shift"],
                i.name,
                lazy.window.togroup(i.name, switch_group=True).when(func=has_window),
                desc=f"Switch to & move focused window to group {i.name}",
            ),
        ]
    )

colors = {
    "background": "#16161e",
    "background_alt": "#24283b",
    "foreground": "#c0caf5",
    "blue": "#7aa2f7",
    "urgent": "#f7768e",
}

layouts = [
    Columns(
        border_focus=colors["blue"],
        border_normal=colors["background_alt"],
        border_width=2,
        margin=1,
    ),
    Max(),
    Accordion(name="accordion", border_width=2, border_focus=colors["blue"],
              border_normal=colors["background_alt"]),
]

widget_defaults = dict(
    font="JetBrainsMono Nerd Font",
    fontsize=13,
    padding=6,
    background=colors["background"],
    foreground=colors["foreground"],
)
extension_defaults = widget_defaults.copy()

wallpaper = "/usr/share/backgrounds/wallpaper.jpg"
screens = [
    Screen(
        top=bar.Bar(
            [
                widget.CurrentLayout(
                    mode="icon", scale=0.47, padding=7,
                    custom_icon_paths=["~/.config/qtile/tokyo-icons"],
                ),
                widget.GroupBox(
                    padding=6, margin_x=8, margin_y=4, borderwidth=2,
                    highlight_method="line", rounded=False,
                    active="#89a4db", inactive="#70799f",
                    highlight_color=colors["background"],
                    this_current_screen_border=colors["blue"], urgent_border=colors["urgent"],
                ),
                widget.WindowName(foreground="#a9b1d6", padding=15, max_chars=70),
                widget.ThermalSensor(update_interval=10, fmt="  {}", foreground="#e0af68", padding=9),
                widget.Volume(update_interval=1, fmt="  {}", mute_format="Mute", foreground="#89a4db",
                              padding=9),
                widget.Battery(format="{char}  {percent:2.0%}", charge_char="",
                               discharge_char="", full_char="", foreground="#73daca",
                               padding=9),
                widget.Clock(update_interval=60, format="%a %d %b", foreground="#9aa5ce", padding=9),
                widget.Clock(update_interval=60, format="%H:%M", fontsize=14, foreground="#9d94ca",
                             padding=10),
                widget.QuickExit(default_text="⏻", countdown_format="{}", fontsize=16,
                                 foreground=colors["urgent"], padding=10),
            ],
            32,
            background=colors["background"],
        ),
        wallpaper=wallpaper if os.path.isfile(wallpaper) else None,
        wallpaper_mode="fill",
    ),
]

mouse = [
    Drag([mod], "Button1", lazy.window.set_position_floating(), start=lazy.window.get_position()),
    Drag([mod], "Button3", lazy.window.set_size_floating(), start=lazy.window.get_size()),
    Click([mod], "Button2", lazy.window.bring_to_front()),
]

dgroups_key_binder = None
dgroups_app_rules = []  # type: list
follow_mouse_focus = True
bring_front_click = False
floats_kept_above = True
cursor_warp = False
floating_layout = layout.Floating(
    border_focus=colors["blue"],
    float_rules=[
        *layout.Floating.default_float_rules,
        Match(wm_class="confirmreset"),  # gitk
        Match(wm_class="makebranch"),  # gitk
        Match(wm_class="maketag"),  # gitk
        Match(wm_class="ssh-askpass"),  # ssh-askpass
        Match(title="branchdialog"),  # gitk
        Match(title="pinentry"),  # GPG key password entry
    ]
)
auto_fullscreen = True
focus_on_window_activation = "smart"
focus_previous_on_window_remove = False
reconfigure_screens = True

auto_minimize = True

wl_input_rules = None

wl_xcursor_theme = "Adwaita"
wl_xcursor_size = 24

idle_inhibitors = []  # type: list

wmname = "LG3D"


@hook.subscribe.client_managed
def terminal_opacity(window):
    if qtile.core.name == "wayland" and any(
        name.lower() == "alacritty" for name in (window.get_wm_class() or [])
    ):
        window.opacity = 0.90


@hook.subscribe.startup_once
def autostart():
    """Usa el compositor integrado de Wayland o Picom en X11."""
    if qtile.core.name == "wayland":
        os.environ["XDG_SESSION_TYPE"] = "wayland"
        os.environ.setdefault("XDG_CURRENT_DESKTOP", "qtile")
        return
    if qtile.core.name != "x11":
        return
    picom = shutil.which("picom")
    if picom and subprocess.run(
        ["pgrep", "-u", str(os.getuid()), "-x", "picom"],
        stdout=subprocess.DEVNULL,
    ).returncode == 1:
        subprocess.Popen(
            [picom, "--config", os.path.expanduser("~/.config/picom/picom.conf")]
        )
