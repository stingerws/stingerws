import {Config} from '@remotion/cli/config';
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setOverwriteOutput(true);
Config.setPixelFormat('yuv420p');
// Optional: use a system Chromium instead of downloading one (e.g. CI containers):
//   REMOTION_BROWSER_EXECUTABLE=/path/to/chromium npm run render:1080
if (process.env.REMOTION_BROWSER_EXECUTABLE) Config.setBrowserExecutable(process.env.REMOTION_BROWSER_EXECUTABLE);
