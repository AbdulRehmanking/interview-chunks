const express        = require("express");
const router         = express.Router();
const productService = require("../services/productService");
const { protect, adminOnly } = require("../middleware/authMiddleware");

// GET /api/v1/products
router.get("/", async (req, res, next) => {
  try {
    const result = await productService.getAll(req.query);
    res.json({ status: "success", ...result });
  } catch (err) { next(err); }
});

// GET /api/v1/products/:id
router.get("/:id", async (req, res, next) => {
  try {
    const product = await productService.getById(req.params.id);
    res.json({ status: "success", data: product });
  } catch (err) { next(err); }
});

// POST /api/v1/products  (protected)
router.post("/", protect, async (req, res, next) => {
  try {
    const { name, price, category } = req.body;
    if (!name || !price || !category) {
      return res.status(422).json({
        status: "error",
        message: "name, price, and category are required"
      });
    }
    const product = await productService.create(req.body);
    res.status(201).json({ status: "success", data: product });
  } catch (err) { next(err); }
});

// PUT /api/v1/products/:id  (protected)
router.put("/:id", protect, async (req, res, next) => {
  try {
    const product = await productService.update(req.params.id, req.body);
    res.json({ status: "success", data: product });
  } catch (err) { next(err); }
});

// DELETE /api/v1/products/:id  (admin only)
router.delete("/:id", protect, adminOnly, async (req, res, next) => {
  try {
    await productService.delete(req.params.id);
    res.status(204).send();
  } catch (err) { next(err); }
});

module.exports = router;
