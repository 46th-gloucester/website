import { globSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import Eleventy from "@11ty/eleventy";
import { minifySync } from "@swc/html";
import { transformSync } from "esbuild";

process.chdir(import.meta.dirname);
rmSync("_site", { recursive: true, force: true });
await new Eleventy().write();

for (const file of globSync("_site/**/*.{html,css,js}")) {
  const source = readFileSync(file, "utf8");
  if (file.endsWith(".html")) {
    const { code, errors } = minifySync(source, {
      collapseWhitespaces: "conservative",
      tagOmission: false,
      quotes: true,
      normalizeAttributes: false,
      removeEmptyAttributes: false,
      removeRedundantAttributes: "none",
      minifyJs: false,
      minifyCss: false,
      minifyJson: false,
    });
    if (errors?.length) throw new Error(`${file}: ${errors[0].message}`);
    writeFileSync(file, code);
  } else {
    const loader = file.endsWith(".css") ? "css" : "js";
    const { code } = transformSync(source, { loader, minify: true, sourcefile: file, logLevel: "warning" });
    writeFileSync(file, code);
  }
}
