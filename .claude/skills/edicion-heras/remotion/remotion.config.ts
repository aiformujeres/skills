/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import {Config} from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
// Mac de 8 GB: pocas pestañas de Chrome a la vez
Config.setConcurrency(2);
// 03/10/26: codificar con el chip de video de la Mac (VideoToolbox). En la M5 Max fue 14 veces más rápido que x264
// y con la misma calidad (SSIM 0,9933 contra 0,9934, con +50 % de bitrate). Para que se use, renderizar con
// --video-bitrate=8M y SIN --crf: con --crf Remotion avisa y vuelve a la CPU (no se rompe).
Config.setHardwareAcceleration("if-possible");
