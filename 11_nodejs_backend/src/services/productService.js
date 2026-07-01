/**
 * Service Layer — Business Logic Only
 * Controllers call services, services don't touch HTTP
 */

// Simulated in-memory DB (replace with real DB in production)
let products = [
  { id: "1", name: "Laptop",  price: 999.99, category: "electronics", stock: 50 },
  { id: "2", name: "Phone",   price: 599.99, category: "electronics", stock: 100 },
  { id: "3", name: "Desk",    price: 299.99, category: "furniture",   stock: 20 },
];

class ProductService {
  async getAll({ category, minPrice, maxPrice, sortBy = "name",
                 order = "asc", page = 1, perPage = 10 }) {
    let result = [...products];

    // Filter
    if (category)  result = result.filter(p => p.category === category);
    if (minPrice)  result = result.filter(p => p.price >= parseFloat(minPrice));
    if (maxPrice)  result = result.filter(p => p.price <= parseFloat(maxPrice));

    // Sort
    result.sort((a, b) => {
      const dir = order === "desc" ? -1 : 1;
      return a[sortBy] > b[sortBy] ? dir : -dir;
    });

    // Paginate
    const total     = result.length;
    const start     = (page - 1) * perPage;
    const paginated = result.slice(start, start + perPage);

    return { data: paginated, total, page, perPage,
             pages: Math.ceil(total / perPage) };
  }

  async getById(id) {
    const product = products.find(p => p.id === id);
    if (!product) throw Object.assign(new Error("Product not found"), { statusCode: 404 });
    return product;
  }

  async create(data) {
    const product = {
      id:         String(Date.now()),
      name:       data.name,
      price:      data.price,
      category:   data.category,
      stock:      data.stock || 0,
      created_at: new Date().toISOString()
    };
    products.push(product);
    return product;
  }

  async update(id, data) {
    const idx = products.findIndex(p => p.id === id);
    if (idx === -1) throw Object.assign(new Error("Product not found"), { statusCode: 404 });
    products[idx] = { ...products[idx], ...data, updated_at: new Date().toISOString() };
    return products[idx];
  }

  async delete(id) {
    const idx = products.findIndex(p => p.id === id);
    if (idx === -1) throw Object.assign(new Error("Product not found"), { statusCode: 404 });
    products.splice(idx, 1);
    return { message: "Product deleted successfully" };
  }
}

module.exports = new ProductService();
