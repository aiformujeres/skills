// Entrada propia del ensamble (no toca src/Root.tsx).
// Render: zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/ensamble/index.ts V2 prueba/v2_mudo.mp4 --muted --gl=angle --log=error
import {registerRoot} from "remotion";
import {RaizV2} from "./Raiz";

registerRoot(RaizV2);
