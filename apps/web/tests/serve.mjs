// Disposable Vite server for the loopback integration test. Closing stdin stops it.
import { createServer } from "vite"
const server = await createServer({ logLevel: "silent" })
try {
  await server.listen()
  console.log("ready")
  for await (const _ of process.stdin) break
} finally {
  await server.close()
}
