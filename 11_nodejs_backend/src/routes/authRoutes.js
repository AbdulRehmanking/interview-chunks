const express = require("express");
const jwt     = require("jsonwebtoken");
const router  = express.Router();

// Fake users DB
const users = {
  "admin@test.com": { password: "admin123", role: "admin", name: "Admin" },
  "user@test.com":  { password: "user123",  role: "user",  name: "User"  },
};

// POST /api/v1/auth/login
router.post("/login", (req, res) => {
  const { email, password } = req.body;
  if (!email || !password) {
    return res.status(400).json({ status: "error", message: "Email and password required" });
  }
  const user = users[email];
  if (!user || user.password !== password) {
    return res.status(401).json({ status: "error", message: "Invalid credentials" });
  }
  const token = jwt.sign(
    { email, role: user.role, name: user.name },
    process.env.JWT_SECRET || "fallback-secret",
    { expiresIn: "1h" }
  );
  const refresh = jwt.sign(
    { email },
    process.env.JWT_REFRESH_SECRET || "refresh-secret",
    { expiresIn: "30d" }
  );
  res.json({ status: "success", data: { access_token: token, refresh_token: refresh } });
});

// POST /api/v1/auth/register
router.post("/register", (req, res) => {
  const { email, password, name } = req.body;
  if (!email || !password || !name) {
    return res.status(400).json({ status: "error", message: "All fields required" });
  }
  if (users[email]) {
    return res.status(409).json({ status: "error", message: "User already exists" });
  }
  users[email] = { password, role: "user", name };
  res.status(201).json({ status: "success", message: "Registered successfully" });
});

module.exports = router;
