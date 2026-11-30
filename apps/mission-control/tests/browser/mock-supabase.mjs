import { createServer } from "node:http";

const server = createServer((request, response) => {
  response.setHeader("content-type", "application/json");
  response.setHeader("cache-control", "no-store");

  if (request.url === "/health") {
    response.writeHead(200).end(JSON.stringify({ ok: true }));
    return;
  }

  if (request.url?.startsWith("/auth/v1/user")) {
    response.writeHead(401).end(JSON.stringify({
      code: "invalid_token",
      message: "No authenticated test session",
    }));
    return;
  }

  response.writeHead(401).end(JSON.stringify({ message: "Unauthenticated test fixture" }));
});

server.listen(3999, "127.0.0.1", () => {
  process.stdout.write("Supabase auth rejection fixture listening on 127.0.0.1:3999\n");
});

for (const signal of ["SIGINT", "SIGTERM"]) {
  process.on(signal, () => server.close(() => process.exit(0)));
}
