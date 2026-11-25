// Entrada propia de T4 (no toca src/Root.tsx).
// Render: zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/tramos/T4/index.ts T4 prueba/v2_T4_mudo.mp4 --muted --gl=angle --log=error
import {registerRoot} from "remotion";
import {RaizT4} from "./Raiz";

registerRoot(RaizT4);
