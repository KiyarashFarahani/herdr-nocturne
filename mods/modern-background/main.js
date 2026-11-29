import { View, div } from "gpui-kit";
import { exec, home, appHome, readTextFile, checking, nextCommand, run, notify } from "herdr";

const SOURCE = `${home()}/Pictures/backgrounds`;
const LAYOUT = "layouts/nocturne.json";
const EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"];

export default class ModernBackground extends View {
  init(_props, cx) {
    if (!checking()) {
      cx.spawn(async (cx) => {
        const setup = await exec("python3", [`${appHome()}/mods/modern-background/initialize.py`, appHome(), home()]);
        if (setup.code !== 0) {
          notify({ title: "Nocturne backgrounds", body: setup.stderr || "Could not install starter images.", level: "error" });
          return;
        }
        await this.pick(cx);
        for (;;) {
          if (await nextCommand() === "shuffle") await this.pick(cx);
        }
      });
    }
  }

  async pick(cx) {
    try {
      const root = appHome();
      const config = JSON.parse(await readTextFile(`${root}/nocturne-background.json`) ?? "{}");
      const directory = config.directory ?? SOURCE;
      if (typeof directory !== "string" || !directory.startsWith("/")) {
        throw new Error("Set directory to an absolute image-folder path in nocturne-background.json.");
      }
      const found = await exec("find", [directory, "-type", "f", "-print0"], { timeout: 30000 });
      if (found.code !== 0) throw new Error(found.stderr || `Cannot read ${directory}`);
      const files = found.stdout.split("\0").filter((x) => EXTENSIONS.some((ext) => x.toLowerCase().endsWith(ext)));
      if (!files.length) throw new Error(`No supported images found in ${directory}. Add JPG, PNG, or WebP images.`);
      const source = files[Math.floor(Math.random() * files.length)];
      const current = `backgrounds/nocturne-${Date.now()}.jpg`;
      const dest = `${root}/${current}`;
      const mkdir = await exec("mkdir", ["-p", `${root}/backgrounds`]);
      if (mkdir.code !== 0) throw new Error(mkdir.stderr || "Cannot create background cache.");
      const converted = await exec("sips", ["-s", "format", "jpeg", source, "--out", dest], { timeout: 30000 });
      if (converted.code !== 0) throw new Error(converted.stderr || `Cannot convert ${source}`);
      const path = `${root}/${LAYOUT}`;
      const layout = JSON.parse(await readTextFile(path));
      layout.background = { image: current, fit: "cover" };
      run("layout.set", { layout });
      cx.notify();
    } catch (error) {
      console.log(`modern-background: ${error}`);
      notify({ title: "Nocturne backgrounds", body: String(error.message ?? error), level: "error" });
    }
  }

  render() { return div().h(0).w(0); }
}
