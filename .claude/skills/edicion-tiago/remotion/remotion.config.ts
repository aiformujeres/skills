// Plantilla del kit (03/10/26). Todo lo de la entrega queda fijo acá y en scripts/render.sh.
import {Config} from "@remotion/cli/config";

Config.setEntryPoint("src/index.ts");
Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95); // por defecto Remotion usa 80 en los cuadros intermedios
Config.setOverwriteOutput(true);
Config.setConcurrency(4);
Config.setCodec("h264");
Config.setPixelFormat("yuv420p");
// Remotion 4.0.530 renderiza con colorSpace "default" (sin etiqueta) si no se le dice nada: Meta lo puede leer como
// BT.601 y lavar los negros. bt709 en rango tv, siempre (correcciones de la tanda, 03/10).
Config.setColorSpace("bt709");
// Chip de video de la Mac (VideoToolbox): renderizar con --video-bitrate=8M y SIN --crf (con --crf vuelve a la CPU).
Config.setHardwareAcceleration("if-possible");
Config.setVideoBitrate("8M");
