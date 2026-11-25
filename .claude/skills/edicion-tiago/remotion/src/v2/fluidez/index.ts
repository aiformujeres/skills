// Entrada propia de la prueba de 48 cps (no toca src/Root.tsx ni el ensamble).
// Render: zsh $K/turno.sh ./node_modules/.bin/remotion render src/v2/fluidez/index.ts Tecnica48 control/fluidez/t48.mp4 --frames=28-147 --muted --gl=angle --log=error
import {registerRoot} from "remotion";
import {RaizFluidez} from "./Raiz";

registerRoot(RaizFluidez);
