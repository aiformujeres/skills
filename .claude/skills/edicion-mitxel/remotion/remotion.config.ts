import {Config} from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
// regla de la Mac: 2 pestañas como mucho
Config.setConcurrency(2);
