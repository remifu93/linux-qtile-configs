"""Install the desktop profile as the current user."""
import argparse
import filecmp
import shutil
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent / "home"
home = Path.home()
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--apply", action="store_true", help="Copiar y respaldar archivos")
parser.add_argument("--plugins", action="store_true", help="Descargar complementos desde GitHub")
args = parser.parse_args()
backup = None


def target(relative):
    dest = home / relative
    for parent in dest.parents:
        if parent == home:
            break
        if parent.is_symlink() or (parent.exists() and not parent.is_dir()):
            raise SystemExit(f"Revisa el directorio {parent}")
    return dest


def checkout(repo, version, relative):
    dest = target(relative)
    if dest.exists() or dest.is_symlink():
        print("Conservado", dest)
        return
    print("Clonar", repo, version)
    if args.apply:
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            work = Path(tmp) / "repo"
            subprocess.run(["git", "clone", "--no-checkout", f"https://github.com/{repo}.git", work], check=True)
            subprocess.run(["git", "-C", work, "checkout", "--detach", version], check=True)
            work.rename(dest)


def install(relative, source, link=False):
    global backup
    dest = target(relative)
    if dest.is_symlink():
        if link and dest.readlink() == source:
            return
    elif dest.is_file():
        if not link and filecmp.cmp(source, dest, shallow=False) and source.stat().st_mode == dest.stat().st_mode:
            return
    elif dest.exists():
        raise SystemExit(f"Ruta ocupada {dest}")
    print("Instalar", dest)
    if not args.apply:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() or dest.is_symlink():
        if backup is None:
            backup = Path(tempfile.mkdtemp(prefix="linux-qtile-backup-", dir=home))
            print("Respaldo", backup)
        saved = backup / relative
        saved.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dest, saved, follow_symlinks=False)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        new = Path(tmp) / dest.name
        if link:
            new.symlink_to(source)
        else:
            shutil.copy2(source, new)
        new.replace(dest)


if args.plugins:
    checkout("ohmyzsh/ohmyzsh", "ed33bfec5bad16c62298af5b2a45a18c41eff314", ".oh-my-zsh")
    checkout("romkatv/powerlevel10k", "8ed1f58e082e1cce85e1d69235d1a906cf3c643e",
             ".oh-my-zsh/custom/themes/powerlevel10k")
    checkout("alexanderjeurissen/ranger_devicons", "1bcaff0366a9d345313dc5af14002cfdcddabb82",
             ".config/ranger/plugins/ranger_devicons")
for source in sorted(root.rglob("*")):
    if "__pycache__" in source.parts or source.suffix == ".pyc":
        continue
    if source.is_symlink():
        raise SystemExit(f"Enlace inesperado {source}")
    if source.is_file():
        install(source.relative_to(root), source)
emoji = Path("/usr/lib/firefox/fonts/TwemojiMozilla.ttf")
if emoji.is_file():
    install(".local/share/fonts/TwemojiMozilla.ttf", emoji, link=True)
else:
    print("Falta Twemoji Mozilla. Instala noto-fonts-emoji para los emojis.")
