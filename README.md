# Linux Qtile Configs

Escritorio Tokyo Night para Arch Linux con Qtile sobre X11 o Wayland. La barra tiene fondo oscuro, indicadores de temperatura, sonido y batería, y un icono para cada modo de ventanas. Alacritty mantiene el 90 % de opacidad mediante Picom en X11 y el compositor de Qtile en Wayland.

## Restaurar en otro ordenador

Para la persona o el agente que haga la instalación, empieza en una cuenta de usuario normal con Arch ya instalado. Comprueba los controladores gráficos del equipo. Conserva el gestor de inicio, los controladores y el sistema de sonido existentes. La máquina de referencia usa LightDM y PipeWire.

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

- Si tu shell de inicio no es Zsh y quieres usarlo, ejecuta `chsh -s "$(command -v zsh)"`.

Elige una sesión después de cerrar la anterior. Recargar la configuración no cambia de X11 a Wayland.

- **Wayland**. Selecciona **Qtile (Wayland)** si el gestor de inicio ofrece esa opción. Si no aparece, inicia sesión en una consola virtual local y ejecuta `~/.config/qtile/start-qtile.sh wayland`. El script ejecuta `qtile start -b wayland`. No uses `startx` ni Picom en esta sesión.
- **X11**. Selecciona **Qtile** en el gestor de inicio o ejecuta `startx "$HOME/.config/qtile/start-qtile.sh"` desde una consola sin sesión gráfica activa. Qtile inicia Picom una sola vez. Si GLX causa fallos gráficos, prueba el backend `xrender` en la copia local de Picom.

En Arch con la versión de Qtile usada aquí, el arranque de Wayland requiere `/usr/bin/Xwayland`. Si ya tenías el perfil X11 instalado, actualiza el repositorio, revisa y aplica los archivos del paso 2 e instala las dependencias adicionales con `sudo pacman -Syu --needed xorg-xwayland qt5-wayland wl-clipboard`. El paquete de Rofi de este equipo incluye soporte Wayland.

En una terminal abierta desde Qtile, comprueba `echo "$XDG_SESSION_TYPE $WAYLAND_DISPLAY"`. En Wayland debe aparecer `wayland` seguido del nombre de la pantalla. Prueba el portapapeles con `printf prueba | wl-copy && wl-paste`. Si el gestor de inicio no ofrece Wayland, puedes seguir usando X11.

### 4. Comprobar el escritorio

- Abre Alacritty y verifica el prompt de dos líneas y los emojis con `printf '🟢 🟠 🟡\n'`. Se enlaza Twemoji Mozilla desde Firefox si está disponible. Si falta, instala `noto-fonts-emoji`, ejecuta `fc-cache -f` y vuelve a abrir Alacritty.
- Ajusta `font.size` en Alacritty según la densidad de la pantalla. El original usa JetBrains Mono a 6.5 puntos. La barra usa JetBrainsMono Nerd Font a 13.
- Prueba los tres modos y los dos lanzadores. En un sobremesa puedes retirar `widget.Battery` de la barra. Comprueba los sensores con `sensors` y el mezclador con `amixer`.
- Si falla la configuración, revisa `~/.local/share/qtile/qtile.log`. Ejecuta `qtile check` después de editar y recarga con Super + Ctrl + R.

## Atajos de Qtile

**Super** es la tecla Windows o Meta. Los números de grupo son los de la fila superior. Los nombres de las teclas corresponden al mapa de teclado estadounidense del equipo original.

### Aplicaciones y sesión

| Teclas | Acción |
| --- | --- |
| Super + Intro | Abrir Alacritty |
| Super + Espacio o Ctrl + Espacio | Buscar aplicaciones con Rofi (drun) |
| Super + R | Ejecutar un comando con Rofi (run) |
| Super + Ctrl + R | Recargar la configuración |
| Super + Ctrl + Q | Salir de Qtile y cerrar la sesión gráfica |
| Ctrl + Alt + F1 a F7 | Cambiar de consola virtual desde Qtile en Wayland |

### Ventanas y grupos

| Teclas | Acción |
| --- | --- |
| Super + 1 a 9 | Mostrar el grupo seleccionado |
| Super + Mayús + 1 a 9 | Mover la ventana al grupo y seguirla |
| Super + coma | Volver al modo anterior entre Columns, Max y Accordion |
| Super + H / L | Ir a izquierda / derecha en Columns o anterior / siguiente en Max y Accordion |
| Super + J / K | Ir abajo / arriba o siguiente / anterior |
| Super + Mayús + Espacio | Enfocar la ventana siguiente |
| Super + W | Cerrar la ventana enfocada |
| Super + F | Alternar pantalla completa |
| Super + T | Alternar entre mosaico y ventana flotante |
| Super + =, Super + Mayús + = o Super + + del teclado numérico | Ampliar la ventana |
| Super + − de la fila superior o del teclado numérico | Reducir la ventana |
| Super + N | Restablecer los márgenes de las ventanas del grupo e igualar las divisiones en Columns |

### Solo en Columns

En estos atajos H, J, K y L corresponden a izquierda, abajo, arriba y derecha.

| Teclas | Acción |
| --- | --- |
| Super + Mayús + H / J / K / L | Reordenar la ventana en esa dirección |
| Super + Ctrl + H / J / K / L | Ampliar la ventana hacia ese lado |
| Super + Mayús + Intro | Alternar entre dividir la columna y mostrar una sola ventana de la columna |

### Ratón y barra

| Gesto | Acción |
| --- | --- |
| Super + arrastrar con botón izquierdo | Mover la ventana flotante |
| Super + arrastrar con botón derecho | Redimensionar la ventana flotante |
| Super + clic central | Traer la ventana al frente |
| Clic en los indicadores laterales de Accordion | Ir a la ventana anterior o siguiente |
| Clic izquierdo / central en el icono del modo | Cambiar al modo siguiente / anterior |
| Clic derecho en el icono del modo | Alternar texto e icono |
| Clic o rueda sobre los grupos | Elegir un grupo o recorrerlos |
| Clic izquierdo / rueda sobre el volumen | Silenciar o reactivar / ajustar el volumen |
| Clic en el botón de salida | Iniciar la cuenta atrás para salir de Qtile. Otro clic la cancela |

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
