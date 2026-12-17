const CURRENCY = "Rs.";

// 1. Grab the elements from your HTML
const menuDiv = document.getElementById("list");
const orderList = document.getElementById("order-list");
const totalSpan = document.getElementById("total");
const message = document.getElementById("message");
const cartNumberInput = document.getElementById("cart-number");
const placeOrderBtn = document.getElementById("place-order");

// 2. Data we keep track of
let menuItems = [];
let cart = {};

// 3. Helper: turn 220.9 into "Rs.220.90"
function formatPrice(amount) {
    return `${CURRENCY}${amount.toFixed(2)}`;
}

// 4. Load products from Flask and show them
async function loadMenu() {
    try {
        const response = await fetch("/menu");
        if (!response.ok) {
            throw new Error("Could not load products");
        }
        menuItems = await response.json();
    } catch (error) {
        menuDiv.textContent = "Could not load products. Please refresh the page.";
        return;
    }

    menuDiv.innerHTML = "";
    menuItems.forEach(item => {
        if (!item.is_available) return;

        const card = document.createElement("div");
        card.className = "card";
        card.innerHTML = `
            <h3>${item.brand}</h3>
            <p>${item.category} - ${formatPrice(item.price)}</p>
            <button data-id="${item.id}">Add</button>
        `;
        menuDiv.appendChild(card);
    });
}

// 5. Click on an "Add" button
menuDiv.addEventListener("click", event => {
    if (event.target.tagName === "BUTTON") {
        const id = event.target.dataset.id;
        cart[id] = (cart[id] || 0) + 1;
        renderCart();
    }
});

// 6. Redraw the cart and the total
function renderCart() {
    orderList.innerHTML = "";
    let total = 0;

    for (const id in cart) {
        const item = menuItems.find(m => m.id === Number(id));
        const lineTotal = item.price * cart[id];
        total += lineTotal;

        const li = document.createElement("li");
        li.textContent = `${item.brand} x ${cart[id]} = ${formatPrice(lineTotal)}`;
        orderList.appendChild(li);
    }
    totalSpan.textContent = total.toFixed(2);
}

// 7. Place the order
placeOrderBtn.addEventListener("click", async () => {
    message.textContent = "";

    const items = Object.keys(cart).map(id => ({
        menu_item_id: Number(id),
        quantity: cart[id]
    }));

    if (items.length === 0) {
        message.textContent = "Your cart is empty.";
        return;
    }

    const cartNumber = Number(cartNumberInput.value);
    if (!cartNumber || cartNumber < 1) {  // This || means "or".
        message.textContent = "Please enter a valid cart number.";
        return;
    }

    placeOrderBtn.disabled = true;

    try {
        const response = await fetch("/orders", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ cart_number: cartNumber, items: items })
        });
        const data = await response.json();  //Coverted the data into JSON that came from Flask.

        if (response.ok) {
            message.textContent = `Order #${data.id} placed. Total: ${formatPrice(data.total)}`;
            cart = {};
            renderCart(); //This renderCart show cart in the website after receiving the data from Flask.
        } else {
            message.textContent = "Error: " + data.error;
        }
    } catch (error) {
        message.textContent = "Could not reach the server. Please try again.";
    } finally {
        placeOrderBtn.disabled = false;
    }
});

loadMenu();