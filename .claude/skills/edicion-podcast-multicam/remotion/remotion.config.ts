import {Config} from "@remotion/cli/config";

// base común (analizar-edicion/base): rspack, jpeg, chip de video. Concurrencia 2 (varios chats a la vez; tope 70 % de la Mac, 19/10/26).
Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setOverwriteOutput(true);
Config.setConcurrency(2);
Config.setHardwareAcceleration("if-possible");
