// Entrada propia de T5 (no toca src/Root.tsx).
// Render: zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/tramos/T5/index.ts T5 v2_T5_mudo.mp4 --muted --gl=angle --log=error
import {registerRoot} from "remotion";
import {RaizT5} from "./Raiz";

registerRoot(RaizT5);
