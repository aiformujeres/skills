import {Config} from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
// Mac de 8 GB y otra sesión renderizando: pocas pestañas de Chrome a la vez
Config.setConcurrency(2);
