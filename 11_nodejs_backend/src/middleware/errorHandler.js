const errorHandler = (err, req, res, next) => {
  console.error(`[ERROR] ${err.message}`, err.stack);

  // JWT errors
  if (err.name === "JsonWebTokenError") {
    return res.status(401).json({ status: "error", message: "Invalid token" });
  }

  // Validation errors
  if (err.name === "ValidationError") {
    return res.status(422).json({
      status: "error",
      message: "Validation failed",
      errors: Object.values(err.errors).map(e => e.message)
    });
  }

  // Default error
  const status  = err.statusCode || 500;
  const message = err.message    || "Internal Server Error";
  res.status(status).json({ status: "error", message });
};

module.exports = errorHandler;
