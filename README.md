# Linux Qtile Configs

Escritorio Tokyo Night para Arch Linux con Qtile sobre X11. La barra tiene fondo oscuro, indicadores de temperatura, sonido y batería, y un icono para cada modo de ventanas. Picom mantiene Alacritty al 90 % de opacidad.

## Restaurar en otro ordenador

Para la persona o el agente que haga la instalación, empieza en una cuenta de usuario normal con Arch ya instalado. Comprueba que Xorg funciona con la GPU del equipo. Conserva el gestor de inicio, los controladores y el sistema de sonido existentes. La máquina de referencia usa LightDM y PipeWire.

### 1. Descargar e instalar las dependencias

Si Git ya está instalado puedes omitir la primera orden. Si el repositorio es privado, usa una cuenta con acceso o clónalo por SSH con una clave propia del nuevo equipo.

```bash
sudo pacman -Syu --needed git
git clone https://github.com/remifu93/linux-qtile-configs.git
cd linux-qtile-configs
cat packages.txt
sudo pacman -Syu --needed $(cat packages.txt)
```

La lista contiene las dependencias del escritorio, incluidas las fuentes, y evita instalar el resto de aplicaciones del PC original. Para otras distribuciones busca los paquetes equivalentes. El perfil se preparó con Qtile 0.37.1 y Alacritty 0.17.0.

### 2. Revisar y aplicar

Ejecuta estos pasos sin sudo. Cierra Thunar y guarda tu trabajo antes de aplicar los cambios. Revisa especialmente los ajustes locales de Zsh y Qtile.

```bash
python install.py --plugins
python install.py --apply --plugins
fc-cache -f
qtile check -c "$HOME/.config/qtile/config.py"
```

La primera orden solo muestra las rutas. La segunda descarga Oh My Zsh, Powerlevel10k y ranger_devicons en las revisiones indicadas en `install.py`. Conserva las instalaciones existentes de estos complementos. Si ya están presentes puedes omitir `--plugins`. El instalador copia el contenido de `home/` a tu carpeta personal y respalda cada archivo sustituido en la ruta `~/linux-qtile-backup-*` que imprime. Los cambios del repositorio se aplican al volver a ejecutar el instalador.

Para deshacer las sustituciones, cierra las aplicaciones afectadas y copia el contenido del respaldo correspondiente con `cp -a ~/linux-qtile-backup-XXXXXXXX/. "$HOME/"`, usando el nombre real. Los archivos recién creados y los complementos descargados se conservan.

### 3. Iniciar y comprobar

- Si tu shell de inicio no es Zsh y quieres usarlo, ejecuta `chsh -s "$(command -v zsh)"`. Cierra la sesión y selecciona **Qtile** en el gestor de inicio X11. Desde una consola sin gestor gráfico puedes usar `startx "$HOME/.config/qtile/start-qtile.sh"`.
- Comprueba que `pgrep -a picom` muestra una sola instancia. Qtile lo inicia al entrar. Si GLX causa fallos gráficos, prueba el backend `xrender` en la copia local de Picom.
- Abre Alacritty y verifica el prompt de dos líneas y los emojis con `printf '🟢 🟠 🟡\\n'`. Se enlaza Twemoji Mozilla desde Firefox si está disponible. Si falta, instala `noto-fonts-emoji`, ejecuta `fc-cache -f` y vuelve a abrir Alacritty.
- Ajusta `font.size` en Alacritty según la densidad de la pantalla. El original usa JetBrains Mono a 6.5 puntos. La barra usa JetBrainsMono Nerd Font a 13.
- Prueba los tres modos y los dos lanzadores. En un sobremesa puedes retirar `widget.Battery` de la barra. Comprueba los sensores con `sensors` y el mezclador con `amixer`.
- Si falla la configuración, revisa `~/.local/share/qtile/qtile.log`. Ejecuta `qtile check` después de editar y recarga con Super + Ctrl + R.

## Atajos

| Teclas | Acción |
| --- | --- |
| Super + Intro | Abrir Alacritty |
| Super + Espacio o Ctrl + Espacio | Buscar aplicaciones con Rofi |
| Super + R | Ejecutar un comando con Rofi |
| Super + coma | Cambiar entre Columns, Max y Accordion |
| Super + H / J / K / L | Mover el foco |
| Super + Mayús + H / J / K / L | Mover ventanas en Columns |
| Super + = / − | Ampliar o reducir la ventana |
| Super + N | Restablecer tamaños |
| Super + 1 a 9 | Cambiar de grupo |
| Super + Mayús + 1 a 9 | Mover la ventana y seguirla |
| Super + F / T / W | Pantalla completa, flotante o cerrar |

## Mapa de archivos

Todas las rutas de esta tabla son relativas a `home/`.

| Ruta | Contenido |
| --- | --- |
| `.config/qtile/` | Barra, reglas, atajos, iconos SVG, redimensionamiento y Accordion con controles laterales |
| `.config/qtile/tokyo-night.rasi` | Tema que Qtile pasa explícitamente a Rofi |
| `.config/rofi/config.rasi` | Estilo predeterminado al ejecutar Rofi directamente |
| `.config/alacritty/` y `.config/picom/` | Paleta, tipografía, transparencia y sincronización vertical |
| `.zshrc` y `.p10k.zsh` | Oh My Zsh, complemento Git y prompt Powerlevel10k |
| `.config/ranger/`, `.config/Thunar/` y `.config/xfce4/` | Iconos de Ranger, acción de terminal y vista de Thunar |
| `.local/share/themes/` y `.config/gtk-*/` | TokyoNight-dark, Papirus Dark y ajustes GTK |
| `.config/Kvantum/` y `.config/environment.d/` | Tema Qt y selección de Kvantum |

El tema GTK incluye su archivo COPYING. La variante de Kvantum se basa en el diseño de Tsu Jan. Consulta también `licenses/` para Kvantum, Oh My Zsh y Powerlevel10k.

Este perfil excluye claves SSH, credenciales, historiales, sesiones del navegador, datos de aplicaciones y ajustes específicos de discos, red y arranque. Para actualizarlo copia solo los archivos que quieras compartir y revisa `git diff --cached` antes de publicar.
