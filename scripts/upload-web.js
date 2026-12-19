import { readdir, readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { PutObjectCommand, S3Client } from "@aws-sdk/client-s3";

const BUCKET = "ev-chargers-web-local";
const ENDPOINT = process.env.S3_ENDPOINT ?? "http://ministack:4566";
const BROWSER_ENDPOINT = process.env.BROWSER_ENDPOINT ?? "http://localhost:4566";

const WEB_DIR = fileURLToPath(new URL("../web/", import.meta.url));

const CONTENT_TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".ico": "image/x-icon",
};

const client = new S3Client({
  region: "us-east-1",
  endpoint: ENDPOINT,
  forcePathStyle: true,
  credentials: { accessKeyId: "test", secretAccessKey: "test" },
});

const listFiles = async (dir) => {
  const files = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) files.push(...(await listFiles(full)));
    else files.push(full);
  }
  return files;
};

const main = async () => {
  for (const file of await listFiles(WEB_DIR)) {
    const key = path.relative(WEB_DIR, file).split(path.sep).join("/");
    await client.send(
      new PutObjectCommand({
        Bucket: BUCKET,
        Key: key,
        Body: await readFile(file),
        ContentType: CONTENT_TYPES[path.extname(file)] ?? "application/octet-stream",
      }),
    );
    console.log(`uploaded ${key}`);
  }

  const api = process.argv[2]?.replace(/\/chargers\/?$/, "");
  console.log(`\nPage: ${BROWSER_ENDPOINT}/${BUCKET}/index.html?api=${api ?? "<URL from npm run url>"}`);
};

main().catch((error) => {
  console.error("Upload failed:", error.message);
  process.exit(1);
});