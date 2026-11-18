import { View, div } from "gpui-kit";
import { exec, home, appHome, readTextFile, checking, nextCommand, run } from "herdr";

const SOURCE = `${home()}/Pictures/backgrounds`;
const LAYOUT = "layouts/nocturne.json";
const EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"];

export default class ModernBackground extends View {
  init(_props, cx) {
    if (!checking()) {
      this.pick(cx);
      cx.spawn(async (cx) => {
        for (;;) {
          if (await nextCommand() === "shuffle") await this.pick(cx);
        }
      });
    }
  }

  async pick(cx) {
    try {
      const found = await exec("find", [SOURCE, "-type", "f", "-print"], { timeout: 30000 });
      const files = found.stdout.split(/\r?\n|\\n/).map((x) => x.trim()).filter((x) => EXTENSIONS.some((ext) => x.toLowerCase().endsWith(ext)));
      if (!files.length) return;
      const source = files[Math.floor(Math.random() * files.length)];
      const root = appHome();
      const current = `backgrounds/nocturne-${Date.now()}.jpg`;
      const dest = `${root}/${current}`;
      await exec("mkdir", ["-p", `${root}/backgrounds`]);
      await exec("sips", ["-s", "format", "jpeg", source, "--out", dest], { timeout: 30000 });
      const path = `${root}/${LAYOUT}`;
      const layout = JSON.parse(await readTextFile(path));
      layout.background = { image: current, fit: "cover" };
      run("layout.set", { layout });
      cx.notify();
    } catch (error) {
      console.log(`modern-background: ${error}`);
    }
  }

  render() { return div().h(0).w(0); }
}
