const state = { products: [], cart: [] };

const $ = (id) => document.getElementById(id);

async function loadProducts() {
  const list = $("productList");
  try {
    const response = await fetch("/api/products");
    if (!response.ok) throw new Error("تعذر تحميل المنتجات");
    state.products = await response.json();
    renderProducts(state.products);
  } catch (error) {
    list.textContent = "تعذر الاتصال بالخادم. تأكد من تشغيل app.py.";
  }
}

function renderProducts(items) {
  const list = $("productList");
  list.replaceChildren();
  if (!items.length) {
    const empty = document.createElement("p");
    empty.className = "notice";
    empty.textContent = "لا توجد منتجات مطابقة.";
    list.appendChild(empty);
    return;
  }
  items.forEach((product) => {
    const card = document.createElement("article");
    card.className = "product";
    const icon = document.createElement("div");
    icon.className = "product-icon";
    icon.textContent = product.image_url || "🛍️";
    const name = document.createElement("h3");
    name.textContent = product.name;
    const price = document.createElement("p");
    price.className = "price";
    price.textContent = `${product.price} ${product.currency} · سعر تجريبي`;
    const add = document.createElement("button");
    add.type = "button";
    add.textContent = "أضف إلى السلة";
    add.addEventListener("click", () => addToCart(product));
    card.append(icon, name, price, add);
    list.appendChild(card);
  });
}

function addToCart(product) {
  state.cart.push(product);
  $("cartCount").textContent = state.cart.length;
}

function openModal(id) {
  $(id).classList.add("open");
  $(id).setAttribute("aria-hidden", "false");
}
function closeModal(id) {
  $(id).classList.remove("open");
  $(id).setAttribute("aria-hidden", "true");
}

$("menuBtn").addEventListener("click", () => $("nav").classList.toggle("open"));
$("nav").querySelectorAll("a").forEach(a => a.addEventListener("click", () => $("nav").classList.remove("open")));

$("searchBtn").addEventListener("click", search);
$("searchInput").addEventListener("input", search);
function search() {
  const q = $("searchInput").value.trim().toLocaleLowerCase("ar");
  renderProducts(state.products.filter(p =>
    p.name.toLocaleLowerCase("ar").includes(q) ||
    p.category.toLocaleLowerCase("ar").includes(q)
  ));
}
$("allProducts").addEventListener("click", () => renderProducts(state.products));
document.querySelectorAll(".category").forEach(button => {
  button.addEventListener("click", () => {
    renderProducts(state.products.filter(p => p.category === button.dataset.category));
    $("products").scrollIntoView({behavior:"smooth"});
  });
});

$("openSeller").addEventListener("click", () => openModal("sellerModal"));
$("closeSeller").addEventListener("click", () => closeModal("sellerModal"));
$("sellerModal").addEventListener("click", e => {
  if (e.target === $("sellerModal")) closeModal("sellerModal");
});

$("sellerForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = event.currentTarget;
  const data = Object.fromEntries(new FormData(form).entries());
  const message = $("sellerMessage");
  message.textContent = "جارٍ إرسال الطلب...";
  try {
    const response = await fetch("/api/sellers", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(data)
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.message || "تعذر حفظ الطلب");
    message.textContent = `${result.message} رقم الطلب: ${result.seller_id}`;
    form.reset();
  } catch (error) {
    message.textContent = error.message + " — تأكد أن الخادم يعمل.";
  }
});

$("cartBtn").addEventListener("click", () => {
  const area = $("cartItems");
  area.replaceChildren();
  if (!state.cart.length) {
    area.textContent = "السلة فارغة.";
    $("cartTotal").textContent = "";
  } else {
    let total = 0;
    state.cart.forEach(p => {
      total += Number(p.price);
      const row = document.createElement("div");
      row.className = "cart-row";
      const name = document.createElement("span");
      name.textContent = p.name;
      const price = document.createElement("b");
      price.textContent = `${p.price} ${p.currency}`;
      row.append(name, price);
      area.appendChild(row);
    });
    $("cartTotal").textContent = `الإجمالي التجريبي: ${total} ر.س`;
  }
  openModal("cartModal");
});
$("closeCart").addEventListener("click", () => closeModal("cartModal"));
$("cartModal").addEventListener("click", e => {
  if (e.target === $("cartModal")) closeModal("cartModal");
});

loadProducts();
