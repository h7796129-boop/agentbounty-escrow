import { createServer } from "node:http";
import { readFile } from "node:fs/promises";
createServer(async (req, res) => {
  const html = await readFile(new URL("./public/index.html", import.meta.url));
  res.writeHead(200, { "content-type": "text/html" }).end(html);
}).listen(8080, () => console.log("http://localhost:8080"));
