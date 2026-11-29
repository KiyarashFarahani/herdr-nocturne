import { View, div } from "gpui-kit";
import { exec, home, appHome, readTextFile, checking, nextCommand, run, notify, window } from "herdr";

export default class ModernBackground extends View {
  async python(args) {
    const candidates = this.interpreter ? [this.interpreter] : window()?.platform === "windows"
      ? [["py", "-3"], ["python"], ["python3"]] : [["python3"], ["python"]];
    for (const candidate of candidates) {
      let result;
      try {
        result = await exec(candidate[0], [...candidate.slice(1), `${appHome()}/mods/modern-background/initialize.py`, appHome(), home(), ...args]);
      } catch { continue; }
      this.interpreter = candidate;
      if (result.code !== 0) throw new Error(result.stderr || "Background setup failed.");
      return result;
    }
    throw new Error("Install Python 3 and make it available as python3, python, or py -3.");
  }

  init(_props, cx) {
    if (checking()) return;
    cx.spawn(async (cx) => {
      try { await this.python([]); }
      catch (error) { this.report(error); }
      await this.pick(cx);
      for (;;) {
        if (await nextCommand() === "shuffle") await this.pick(cx);
      }
    });
  }

  report(error) {
    console.log(`modern-background: ${error}`);
    notify({ title: "Nocturne backgrounds", body: String(error.message ?? error), level: "error" });
  }

  async pick(cx) {
    try {
      const result = await this.python(["--shuffle"]);
      const layout = JSON.parse(await readTextFile(`${appHome()}/layouts/nocturne.json`));
      layout.background = { image: JSON.parse(result.stdout).image, fit: "cover" };
      run("layout.set", { layout });
      cx.notify();
    } catch (error) { this.report(error); }
  }

  render() { return div().h(0).w(0); }
}
