const express = require("express");
const path = require("path");
const net = require("net");
const cors = require("cors");

const app = express();
const PORT = 3000;

app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

// ================= SIGNAL PROCESSING =================
let baseline = 0;
const alpha = 0.1;

// SAME values as Arduino / Serial code
const LEFT_THRESHOLD = -15;
const RIGHT_THRESHOLD = 15;
const BLINK_THRESHOLD = 150;
const MIN_BLINK_INTERVAL = 400;

// ===== DEVICE CONNECTION TRACKING =====
let lastSeenTime = 0;
const DEVICE_TIMEOUT = 10000; // ms (10 seconds)
let lastBlinkTime = 0;

// Shared output
let sharedData = {
  signal: 0,
  baseline: 0,
  blink: 0,
  dir: "NEUTRAL"
};

// ================= HTTP =================
app.get("/", (req, res) => {
  res.sendFile(path.join(__dirname, "public", "index.html"));
});

// ===== RECEIVE DATA FROM NODEMCU =====
app.post("/data", (req, res) => {

  console.log("📡 DATA FROM NODEMCU:", req.body);

  const signal = req.body.signal;
  if (signal === undefined) {
    return res.sendStatus(400);
  }

  // ⭐ Mark device as alive
  lastSeenTime = Date.now();

  // ----- Baseline -----
  baseline = (1 - alpha) * baseline + alpha * signal;
  const diff = signal - baseline;
  console.log("Signal:", signal);
console.log("Baseline:", baseline.toFixed(2));
console.log("Difference:", diff.toFixed(2));

  // ----- Blink detection -----
  const now = Date.now();
  let blink = 0;
  if (
    Math.abs(diff) > BLINK_THRESHOLD &&
    now - lastBlinkTime > MIN_BLINK_INTERVAL
  ) {
    blink = 1;
    lastBlinkTime = now;
    console.log("👁 BLINK");
  }

  // ----- Direction -----
  let dir = "NEUTRAL";
  if (diff < LEFT_THRESHOLD) dir = "LEFT";
  else if (diff > RIGHT_THRESHOLD) dir = "RIGHT";

  sharedData = {
    signal: Math.round(signal),
    baseline: Math.round(baseline),
    blink,
    dir
  };

  res.sendStatus(200);
});

// ===== DASHBOARD DATA =====
app.get("/data", (req, res) => {
  const connected = Date.now() - lastSeenTime < DEVICE_TIMEOUT;

  // ❌ NodeMCU disconnected → STOP GRAPH
  if (!connected) {
    return res.json({
      connected: false
    });
  }

  // ✅ Live data
  res.json({
    connected: true,
    ...sharedData
  });
});

// ================= TCP (PYTHON GAMES) =================
net.createServer(socket => {
  console.log("🎮 Python Game Connected");

  const timer = setInterval(() => {
    if (!socket.destroyed) {
      socket.write(
        JSON.stringify({
          connected: Date.now() - lastSeenTime < DEVICE_TIMEOUT,
          ...sharedData
        }) + "\n"
      );
    }
  }, 50);

  socket.on("close", () => clearInterval(timer));
  socket.on("error", () => clearInterval(timer));

}).listen(9000, () => {
  console.log("🎮 TCP Game Server on port 9000");
});

// ================= START =================
app.listen(PORT, "0.0.0.0", () => {
  console.log("=================================");
  console.log("      NEURAL ADMINS SERVER");
  console.log("=================================");
  console.log("Dashboard:");
  console.log("http://localhost:3000");
  console.log("");
  console.log("Network:");
  console.log("http://10.146.202.234:3000");
  console.log("");
  console.log("NodeMCU endpoint:");
  console.log("http://10.146.202.234:3000/data");
  console.log("");
  console.log("Python TCP:");
  console.log("127.0.0.1:9000");
  console.log("=================================");
});