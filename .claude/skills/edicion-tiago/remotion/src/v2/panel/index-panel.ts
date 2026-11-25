// Entrada propia del panel de la agencia (no toca src/Root.tsx).
// Render: npx remotion render src/v2/panel/index-panel.ts Panel <salida.mp4>
import {registerRoot} from "remotion";
import {RaizPanel} from "./RaizPanel";

registerRoot(RaizPanel);
