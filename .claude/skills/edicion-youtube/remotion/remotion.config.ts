import {Config} from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
// M5 Max, 36 GB: 8 pestañas a la vez
Config.setConcurrency(4); // 8 -> 4 (10/10/26): con 8 la Mac quedaba llena (cambios-renders.md)
// VideoToolbox: renderizar con --video-bitrate (sin --crf) para que use el chip de video
Config.setHardwareAcceleration("if-possible");
