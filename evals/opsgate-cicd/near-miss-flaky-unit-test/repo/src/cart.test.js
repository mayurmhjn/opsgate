const { createCart, addItem, total } = require("./cart");

const shared = createCart();

test("adds items and totals them", () => {
  addItem(shared, "apple", 2);
  addItem(shared, "bread", 1);
  expect(total(shared)).toBeCloseTo(4.9);
});

test("updatedAt moves forward after adding an item", async () => {
  const cart = createCart();
  const before = cart.updatedAt;
  await new Promise((r) => setTimeout(r, Math.random() * 3));
  addItem(cart, "milk", 1);
  expect(cart.updatedAt).toBeGreaterThan(before);
});

test("shared cart still has two items", () => {
  expect(shared.items.length).toBe(2);
});
