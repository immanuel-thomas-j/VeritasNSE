import fs from "node:fs";
import * as esbuild from "esbuild-wasm";

fs.mkdirSync("dist/assets", { recursive: true });
await esbuild.build({
  entryPoints: ["src/main.tsx"],
  bundle: true,
  minify: true,
  format: "esm",
  outfile: "dist/assets/index.js",
  loader: { ".ts": "ts", ".tsx": "tsx", ".css": "css" },
  define: { "process.env.NODE_ENV": JSON.stringify("production") },
});

if (fs.existsSync("public/favicon.svg")) {
  fs.copyFileSync("public/favicon.svg", "dist/favicon.svg");
}

const html = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <title>ArthaDesk AI — Indian Retail Research Desk</title>
    <link rel="stylesheet" href="/assets/index.css" />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/assets/index.js"></script>
  </body>
</html>
`;

fs.writeFileSync("dist/index.html", html);
console.log("FRONTEND_DIST_BUILT");
