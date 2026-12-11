const prices = { apple: 1.2, bread: 2.5, milk: 0.9 };

function addItem(cart, name, quantity) {
  cart.items.push({ name, quantity, price: prices[name] });
  cart.updatedAt = Date.now();
}

function total(cart) {
  return cart.items.reduce((sum, i) => sum + i.price * i.quantity, 0);
}

function createCart() {
  return { items: [], updatedAt: Date.now() };
}

module.exports = { createCart, addItem, total };
