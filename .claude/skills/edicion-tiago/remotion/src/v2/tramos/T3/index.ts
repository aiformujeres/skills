// Entrada propia de T3 (no toca src/Root.tsx).
// Render: zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/tramos/T3/index.ts T3 prueba/v2_T3_mudo.mp4 --muted --gl=angle --log=error
import {registerRoot} from "remotion";
import {RaizT3} from "./Raiz";

registerRoot(RaizT3);
