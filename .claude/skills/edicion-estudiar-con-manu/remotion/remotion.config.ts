import {Config} from "@remotion/cli/config";

// base común (analizar-edicion/base): rspack, jpeg, chip de video. Concurrencia 4 como mucho (tope de la Mac, 18/10/26). 16:9 de YouTube, 1920x1080.
Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setOverwriteOutput(true);
Config.setConcurrency(4);
Config.setHardwareAcceleration("if-possible");
