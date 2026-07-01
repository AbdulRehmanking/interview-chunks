/**
 * CHUNK 11 — Node.js Clean Architecture Backend
 * ===============================================
 * Structure:
 *   src/
 *   ├── app.js              ← Express setup
 *   ├── config/             ← Environment config
 *   ├── middleware/         ← Auth, error handling, validation
 *   ├── routes/             ← Route definitions
 *   ├── controllers/        ← Request/response handling
 *   ├── services/           ← Business logic
 *   └── models/             ← Data models
 */

const express    = require("express");
const helmet     = require("helmet");
const cors       = require("cors");
const rateLimit  = require("express-rate-limit");
require("dotenv").config();

const authRoutes    = require("./routes/authRoutes");
const productRoutes = require("./routes/productRoutes");
const errorHandler  = require("./middleware/errorHandler");

const app = express();

// ── Security Middleware ───────────────────────────────────────
app.use(helmet());           // Set security HTTP headers
app.use(cors({
  origin: process.env.ALLOWED_ORIGINS?.split(",") || "*",
  methods: ["GET", "POST", "PUT", "PATCH", "DELETE"],
}));

// ── Rate Limiting ─────────────────────────────────────────────
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000,  // 15 minutes
  max: 100,                   // 100 requests per window
  message: { error: "Too many requests, please try again later." }
});
app.use("/api/", limiter);

// ── Body Parsing ──────────────────────────────────────────────
app.use(express.json({ limit: "10mb" }));
app.use(express.urlencoded({ extended: true }));

// ── Request Logger ────────────────────────────────────────────
app.use((req, _res, next) => {
  console.log(`[${new Date().toISOString()}] ${req.method} ${req.path}`);
  next();
});

// ── Routes ────────────────────────────────────────────────────
app.get("/api/v1/health", (_req, res) => {
  res.json({ status: "healthy", timestamp: new Date().toISOString() });
});

app.use("/api/v1/auth",     authRoutes);
app.use("/api/v1/products", productRoutes);

// ── 404 Handler ───────────────────────────────────────────────
app.use((_req, res) => {
  res.status(404).json({ status: "error", message: "Route not found" });
});

// ── Global Error Handler ──────────────────────────────────────
app.use(errorHandler);

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`🚀 Server running on port ${PORT}`));

module.exports = app;
