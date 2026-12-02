const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const output = path.join(root, "dist");
const apiUrl = new URL(
    process.env.LIBRARY_API_URL || "https://techno-library-api.onrender.com/api"
);

if (
    apiUrl.protocol !== "https:" ||
    apiUrl.pathname.replace(/\/$/, "") !== "/api" ||
    apiUrl.username ||
    apiUrl.password ||
    apiUrl.search ||
    apiUrl.hash
) {
    throw new Error("LIBRARY_API_URL must be an HTTPS Render API URL ending in /api.");
}

fs.rmSync(output, { recursive: true, force: true });
fs.mkdirSync(output, { recursive: true });

for (const name of fs.readdirSync(root)) {
    if (name.endsWith(".html")) {
        fs.copyFileSync(path.join(root, name), path.join(output, name));
    }
}

for (const directory of ["css", "js"]) {
    fs.cpSync(
        path.join(root, directory),
        path.join(output, directory),
        { recursive: true }
    );
}

fs.writeFileSync(
    path.join(output, "js", "runtime-config.js"),
    'window.LIBRARY_API_URL = "/api";\n'
);
fs.writeFileSync(
    path.join(output, "_redirects"),
    `/api/* ${apiUrl.origin}/api/:splat 200\n`
);
