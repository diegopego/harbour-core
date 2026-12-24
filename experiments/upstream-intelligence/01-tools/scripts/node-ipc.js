// Ponte Content-Length do LSP para as mensagens Node IPC do servidor.
const { fork } = require("node:child_process");

const child = fork(process.argv[2], [], {
    stdio: ["ignore", "ignore", "inherit", "ipc"],
});
let buffer = Buffer.alloc(0);
process.stdin.on("data", (chunk) => {
    buffer = Buffer.concat([buffer, chunk]);
    for (;;) {
        const delimiter = buffer.indexOf("\r\n\r\n");
        if (delimiter < 0) return;
        const length = Number(/Content-Length: (\d+)/i.exec(buffer.subarray(0, delimiter).toString())[1]);
        const start = delimiter + 4;
        if (buffer.length < start + length) return;
        child.send(JSON.parse(buffer.subarray(start, start + length).toString()));
        buffer = buffer.subarray(start + length);
    }
});
child.on("message", (message) => {
    const payload = Buffer.from(JSON.stringify(message));
    process.stdout.write(Buffer.concat([Buffer.from(`Content-Length: ${payload.length}\r\n\r\n`), payload]));
});
process.stdin.on("end", () => child.disconnect());
process.on("SIGTERM", () => child.kill());
child.on("exit", (code) => process.exit(code ?? 1));
