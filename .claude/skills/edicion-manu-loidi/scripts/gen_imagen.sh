#!/bin/zsh
# Una imagen del video con Codex imagegen (gratis con la cuenta de ChatGPT): foto realista vertical 1024x1536.
# uso: zsh gen_imagen.sh <carpeta del video> <nombre> "<escena en inglés, concreta: quién, dónde, qué hace, luz>"
#   -> <carpeta>/ia/<nombre>.png, copiada a remotion/public/<nombre>.png. Se pueden lanzar 3-4 a la vez con &.
# SIN pedir "franja oscura para el subtítulo": en la v3 dejó una franja gris en la foto (juez v3b).
# Si sale oscura, en plan.py LUZ = {'<nombre>': 1.3}; si no sirve, otra escena con otro nombre (nombre2).
C="${1:A}"; N="$2"; E="$3"
[ -n "$E" ] || { echo 'uso: zsh gen_imagen.sh <carpeta> <nombre> "<escena>"'; exit 1; }
mkdir -p "$C/ia" "$C/remotion/public"; cd "$C/ia"
codex exec --skip-git-repo-check -s workspace-write -C "$PWD" -o "ultimo_$N.txt" "\$imagegen Generate ONE photorealistic vertical image, 9:16 portrait (1024x1536), and save it in the current directory as $N.png. Scene: $E Cinematic, shallow depth of field, 35mm film look, realistic, natural colors slightly desaturated, no readable text, no logos." < /dev/null > "codex_$N.log" 2>&1
if [ -f "$N.png" ]; then cp "$N.png" "$C/remotion/public/$N.png"; echo "$N listo: ia/$N.png"
else echo "$N FALLÓ: mirar ia/codex_$N.log"; exit 1; fi
