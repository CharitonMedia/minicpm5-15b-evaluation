/** Call the installed OpenBot dev client's typed desktop API. */
const pages = await (await fetch("http://127.0.0.1:9333/json/list")).json();
const page = pages.find((target) => target.type === "page" && target.url === "http://localhost:5173/");
if (!page) throw new Error("OpenBot's registered dev window is unavailable.");
const socket = new WebSocket(page.webSocketDebuggerUrl);
let requestId = 0;
const requests = new Map();
socket.addEventListener("message", ({ data }) => {
  const message = JSON.parse(data);
  const request = requests.get(message.id);
  if (request) {
    requests.delete(message.id);
    if (message.error) request.reject(new Error(message.error.message));
    else request.resolve(message.result);
  }
});
await new Promise((resolve, reject) => {
  socket.addEventListener("open", resolve, { once: true });
  socket.addEventListener("error", reject, { once: true });
});
function send(method, params) {
  return new Promise((resolve, reject) => {
    const id = ++requestId;
    requests.set(id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params }));
  });
}
try {
  const input = JSON.parse(await Bun.stdin.text());
  const result = await send("Runtime.evaluate", {
    expression: "("+input.expression+")("+JSON.stringify(input.params)+")",
    awaitPromise: true, returnByValue: true,
  });
  if (result.exceptionDetails) {
    throw new Error(result.exceptionDetails.exception?.description ?? result.exceptionDetails.text);
  }
  process.stdout.write(JSON.stringify(result.result.value ?? null)+"\n");
} finally {
  socket.close();
}
