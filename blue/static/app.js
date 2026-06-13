const API = "http://localhost:8000";
const WS_URL = "ws://localhost:8000/ws/chat";

let token = localStorage.getItem("token") || null;
let userData = null;
let cart = JSON.parse(localStorage.getItem("cart") || "[]");
let ws = null;
let currentView = "catalogo";

let adminSupportUsers = {};
let adminSelectedUser = null;


document.addEventListener("DOMContentLoaded", () => {
    if (token) {
        parseToken();
    }
    updateAuthUI();
    loadProducts();
    updateCartBadge();
    showView("catalogo");
});

function parseToken() {
    try {
        const payload = JSON.parse(atob(token.split(".")[1]));
        userData = payload;
    } catch (e) {
        token = null;
        userData = null;
        localStorage.removeItem("token");
    }
}

function updateAuthUI() {
    const guestNav = document.getElementById("nav-guest");
    const userNav = document.getElementById("nav-user");
    const adminLink = document.getElementById("nav-admin-link");
    const chatWidget = document.getElementById("chat-widget");

    if (token && userData) {
        guestNav.classList.add("hidden");
        userNav.classList.remove("hidden");
        document.getElementById("nav-username").textContent = userData.email;

        if (userData.admin) {
            adminLink.classList.remove("hidden");
            chatWidget.classList.add("hidden");
        } else {
            adminLink.classList.add("hidden");
            chatWidget.classList.remove("hidden");
        }
        connectWebSocket();
    } else {
        guestNav.classList.remove("hidden");
        userNav.classList.add("hidden");
        chatWidget.classList.add("hidden");
        if (ws) {
            ws.close();
            ws = null;
        }
    }
}

async function doLogin() {
    const email = document.getElementById("login-email").value.trim();
    const password = document.getElementById("login-password").value;
    const errorEl = document.getElementById("login-error");
    errorEl.classList.add("hidden");

    if (!email || !password) {
        errorEl.textContent = "Completa todos los campos.";
        errorEl.classList.remove("hidden");
        return;
    }

    const formData = new URLSearchParams();
    formData.append("username", email);
    formData.append("password", password);

    try {
        const res = await fetch(`${API}/usuarios/login`, {
            method: "POST",
            headers: { "Content-Type": "application/x-www-form-urlencoded" },
            body: formData
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || "Credenciales inválidas");
        }

        const data = await res.json();
        token = data.access_token;
        localStorage.setItem("token", token);
        cart = [];
        saveCart();
        updateCartBadge();
        parseToken();
        updateAuthUI();
        showView("catalogo");
    } catch (err) {
        errorEl.textContent = err.message;
        errorEl.classList.remove("hidden");
    }
}

async function doRegister() {
    const nombre = document.getElementById("reg-name").value.trim();
    const email = document.getElementById("reg-email").value.trim();
    const telefono = document.getElementById("reg-phone").value.trim();
    const password = document.getElementById("reg-password").value;
    const errorEl = document.getElementById("register-error");
    const successEl = document.getElementById("register-success");
    errorEl.classList.add("hidden");
    successEl.classList.add("hidden");

    if (!nombre || !email || !telefono || !password) {
        errorEl.textContent = "Completa todos los campos.";
        errorEl.classList.remove("hidden");
        return;
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        errorEl.textContent = "Correo electrónico inválido.";
        errorEl.classList.remove("hidden");
        return;
    }

    if (telefono.length !== 10) {
        errorEl.textContent = "Teléfono inválido.";
        errorEl.classList.remove("hidden");
        return;
    }

    try {
        const res = await fetch(`${API}/usuarios/register`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                nombre: nombre,
                email: email,
                telefono: telefono,
                "contraseña": password
            })
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || "Error al registrar");
        }

        successEl.textContent = "¡Cuenta creada! Ya puedes iniciar sesión.";
        successEl.classList.remove("hidden");
        document.getElementById("reg-name").value = "";
        document.getElementById("reg-email").value = "";
        document.getElementById("reg-phone").value = "";
        document.getElementById("reg-password").value = "";
    } catch (err) {
        errorEl.textContent = err.message;
        errorEl.classList.remove("hidden");
    }
}

function logout() {
    token = null;
    userData = null;
    localStorage.removeItem("token");
    cart = [];
    saveCart();
    updateCartBadge();
    if (ws) {
        ws.close();
        ws = null;
    }
    adminSupportUsers = {};
    adminSelectedUser = null;
    updateAuthUI();
    showView("catalogo");
}

function showView(viewName) {
    currentView = viewName;
    const sections = document.querySelectorAll(".view-section");
    sections.forEach(s => s.classList.add("hidden"));

    const target = document.getElementById(`view-${viewName}`);
    if (target) {
        target.classList.remove("hidden");
    }

    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.remove("active");
        if (link.dataset.view === viewName) {
            link.classList.add("active");
        }
    });

    if (viewName === "catalogo") loadProducts();
    if (viewName === "carrito") renderCart();
    if (viewName === "checkout") renderCheckout();
    if (viewName === "admin" && userData && userData.admin) {
        switchAdminTab("crear-producto");
    }
}

function switchAuthTab(tab) {
    const loginTab = document.getElementById("tab-login");
    const regTab = document.getElementById("tab-register");
    const loginForm = document.getElementById("form-login");
    const regForm = document.getElementById("form-register");

    if (tab === "login") {
        loginTab.classList.add("bg-indigo-600/20", "text-indigo-300");
        loginTab.classList.remove("text-gray-500");
        regTab.classList.remove("bg-indigo-600/20", "text-indigo-300");
        regTab.classList.add("text-gray-500");
        loginForm.classList.remove("hidden");
        regForm.classList.add("hidden");
    } else {
        regTab.classList.add("bg-indigo-600/20", "text-indigo-300");
        regTab.classList.remove("text-gray-500");
        loginTab.classList.remove("bg-indigo-600/20", "text-indigo-300");
        loginTab.classList.add("text-gray-500");
        regForm.classList.remove("hidden");
        loginForm.classList.add("hidden");
    }
}

function switchAdminTab(tabName) {
    document.querySelectorAll(".admin-panel").forEach(p => p.classList.add("hidden"));
    const target = document.getElementById(`admin-${tabName}`);
    if (target) target.classList.remove("hidden");

    document.querySelectorAll(".admin-tab").forEach(t => {
        t.classList.remove("bg-indigo-600/20", "text-indigo-300");
        t.classList.add("text-gray-200");
    });
    event.target.classList.add("bg-indigo-600/20", "text-indigo-300");
    event.target.classList.remove("text-gray-400");

    if (tabName === "listar-usuarios") loadUsers();
    if (tabName === "listar-ordenes") loadOrders();
}
async function loadProducts() {
    const grid = document.getElementById("products-grid");
    const noProducts = document.getElementById("no-products");

    try {
        const res = await fetch(`${API}/productos/all`);
        const products = await res.json();

        if (products.length === 0) {
            grid.innerHTML = "";
            noProducts.classList.remove("hidden");
            return;
        }

        noProducts.classList.add("hidden");
        grid.innerHTML = products.map(p => {
            const imgSrc = p.imagen
                ? `/static/uploads/${p.imagen}`
                : `https://placehold.co/300x200/1A63FF/FFFFFF?text=${encodeURIComponent(p.nombre)}`;
            return `
                <div class="product-card bg-sky-400 rounded-xl overflow-hidden border border-blue-900/30">
                    <img src="${imgSrc}" alt="${p.nombre}" class="w-full h-40 object-cover" onerror="this.src='https://placehold.co/300x200/1A63FF/FFFFFF?text=Producto'">
                    <div class="p-4">
                        <h3 class="font-semibold text-gray-100 text-sm mb-1">${p.nombre}</h3>
                        <p class="text-blue-700 font-bold text-lg mb-1">$${Number(p.precio).toFixed(2)}</p>
                        <p class="text-xs mb-3">Stock: ${p.stock}</p>
                        ${p.stock > 0
                    ? `<button onclick="addToCart(${p.id}, '${p.nombre.replace(/'/g, "\\'")}', ${p.precio}, '${imgSrc.replace(/'/g, "\\'")}')" class="w-full bg-blue-700 hover:bg-blue-900 text-white py-2 rounded-lg text-sm transition">Agregar al carrito</button>`
                    : `<button disabled class="w-full bg-gray-700 text-gray-500 py-2 rounded-lg text-sm cursor-not-allowed">Sin stock</button>`
                }
                    </div>
                </div>
            `;
        }).join("");
    } catch (err) {
        grid.innerHTML = `<p class="text-red-400 col-span-full text-center">Error al cargar productos.</p>`;
    }
}

function addToCart(id, nombre, precio, imagen) {
    const existing = cart.find(item => item.id === id);
    if (existing) {
        existing.cantidad++;
    } else {
        cart.push({ id, nombre, precio, imagen, cantidad: 1 });
    }
    saveCart();
    updateCartBadge();
}

function removeFromCart(id) {
    cart = cart.filter(item => item.id !== id);
    saveCart();
    updateCartBadge();
    renderCart();
}

function updateCartQty(id, delta) {
    const item = cart.find(i => i.id === id);
    if (!item) return;
    item.cantidad += delta;
    if (item.cantidad <= 0) {
        removeFromCart(id);
        return;
    }
    saveCart();
    updateCartBadge();
    renderCart();
}

function saveCart() {
    localStorage.setItem("cart", JSON.stringify(cart));
}

function updateCartBadge() {
    const badge = document.getElementById("cart-count");
    const total = cart.reduce((sum, i) => sum + i.cantidad, 0);
    if (total > 0) {
        badge.textContent = total;
        badge.classList.remove("hidden");
    } else {
        badge.classList.add("hidden");
    }
}

function getCartTotal() {
    return cart.reduce((sum, i) => sum + (i.precio * i.cantidad), 0);
}

function renderCart() {
    const container = document.getElementById("cart-items");
    const emptyMsg = document.getElementById("cart-empty");
    const summary = document.getElementById("cart-summary");

    if (cart.length === 0) {
        container.innerHTML = "";
        emptyMsg.classList.remove("hidden");
        summary.classList.add("hidden");
        return;
    }

    emptyMsg.classList.add("hidden");
    summary.classList.remove("hidden");

    container.innerHTML = cart.map(item => `
        <div class="bg-sky-500 rounded-xl p-4 border border-blue-500/30 flex items-center gap-4">
            <img src="${item.imagen}" alt="${item.nombre}" class="w-16 h-16 object-cover rounded-lg" onerror="this.src='https://placehold.co/64x64/1a1545/6366f1?text=P'">
            <div class="flex-1">
                <h4 class="text-gray-100 font-medium text-sm">${item.nombre}</h4>
                <p class="text-blue-200 text-sm">$${Number(item.precio).toFixed(2)}</p>
            </div>
            <div class="flex items-center gap-2">
                <button onclick="updateCartQty(${item.id}, -1)" class="bg-blue-800 border border-indigo-900/50 text-gray-200 w-8 h-8 rounded-lg hover:text-white transition">−</button>
                <span class="text-gray-200 font-medium w-6 text-center">${item.cantidad}</span>
                <button onclick="updateCartQty(${item.id}, 1)" class="bg-blue-800 border border-indigo-900/50 text-gray-200 w-8 h-8 rounded-lg hover:text-white transition">+</button>
            </div>
            <p class="text-blue-200 font-bold w-20 text-right">$${(item.precio * item.cantidad).toFixed(2)}</p>
            <button onclick="removeFromCart(${item.id})" class="text-red-400 hover:text-red-300 transition text-lg">✕</button>
        </div>
    `).join("");

    document.getElementById("cart-total").textContent = `$${getCartTotal().toFixed(2)}`;
}

function renderCheckout() {
    const loginMsg = document.getElementById("checkout-login-msg");
    const formContainer = document.getElementById("checkout-form-container");

    if (!token || !userData) {
        loginMsg.classList.remove("hidden");
        formContainer.classList.add("hidden");
        return;
    }

    loginMsg.classList.add("hidden");
    formContainer.classList.remove("hidden");

    const itemsContainer = document.getElementById("checkout-items");
    itemsContainer.innerHTML = cart.map(item => `
        <div class="flex justify-between text-neutral-100">
            <span>${item.nombre} x${item.cantidad}</span>
            <span class="text-neutral-100">$${(item.precio * item.cantidad).toFixed(2)}</span>
        </div>
    `).join("");

    document.getElementById("checkout-total").textContent = `$${getCartTotal().toFixed(2)}`;
}

async function placeOrder() {
    const address = document.getElementById("checkout-address").value.trim();
    const errorEl = document.getElementById("checkout-error");
    errorEl.classList.add("hidden");

    if (!address) {
        errorEl.textContent = "Ingresa una dirección de envío.";
        errorEl.classList.remove("hidden");
        return;
    }

    if (cart.length === 0) {
        errorEl.textContent = "Tu carrito está vacío.";
        errorEl.classList.remove("hidden");
        return;
    }

    const folio = "FOL-" + Math.random().toString(36).substring(2, 8).toUpperCase();

    const orderData = {
        folio: folio,
        direccion_envio: address,
        detalles: cart.map(item => ({
            producto_id: item.id,
            cantidad: item.cantidad
        }))
    };

    try {
        const res = await fetch(`${API}/ordenes/add`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify(orderData)
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || "Error al crear la orden");
        }

        const result = await res.json();
        cart = [];
        saveCart();
        updateCartBadge();
        showView("catalogo");
    } catch (err) {
        errorEl.textContent = err.message;
        errorEl.classList.remove("hidden");
    }
}

function updateFileLabel(input) {
    const label = document.getElementById("file-name");
    label.textContent = input.files.length > 0 ? input.files[0].name : "Ningún archivo seleccionado";
}

async function createProduct() {
    const nombre = document.getElementById("prod-nombre").value.trim();
    const precio = document.getElementById("prod-precio").value;
    const stock = document.getElementById("prod-stock").value;
    const imagenInput = document.getElementById("prod-imagen");
    const errorEl = document.getElementById("prod-error");
    const successEl = document.getElementById("prod-success");
    errorEl.classList.add("hidden");
    successEl.classList.add("hidden");

    if (!nombre || !precio || !stock) {
        errorEl.textContent = "Completa todos los campos.";
        errorEl.classList.remove("hidden");
        return;
    }

    if (stock < 0) {
        errorEl.textContent = "El stock no puede ser negativo.";
        errorEl.classList.remove("hidden");
        return;
    }

    if (precio < 0) {
        errorEl.textContent = "El precio no puede ser negativo.";
        errorEl.classList.remove("hidden");
        return;
    }

    const formData = new FormData();
    formData.append("nombre", nombre);
    formData.append("precio", precio);
    formData.append("stock", stock);
    if (imagenInput.files.length > 0) {
        formData.append("imagen", imagenInput.files[0]);
    }

    try {
        const res = await fetch(`${API}/productos/add`, {
            method: "POST",
            headers: {
                "Authorization": `Bearer ${token}`
            },
            body: formData
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || "Error al crear producto");
        }

        successEl.textContent = "¡Producto creado exitosamente!";
        successEl.classList.remove("hidden");
        document.getElementById("prod-nombre").value = "";
        document.getElementById("prod-precio").value = "";
        document.getElementById("prod-stock").value = "";
        imagenInput.value = "";
        document.getElementById("file-name").textContent = "Ningún archivo seleccionado";
    } catch (err) {
        errorEl.textContent = err.message;
        errorEl.classList.remove("hidden");
    }
}

async function loadUsers() {
    const tbody = document.getElementById("users-table-body");
    try {
        const res = await fetch(`${API}/usuarios/all`, {
            headers: { "Authorization": `Bearer ${token}` }
        });
        if (!res.ok) throw new Error("Error al cargar usuarios");
        const users = await res.json();
        tbody.innerHTML = users.map(u => `
            <tr class="text-white">
                <td>${u.id}</td>
                <td class="text-white">${u.nombre}</td>
                <td class="text-white">${u.email}</td>
                <td class="text-white">${u.telefono}</td>
                <td>${u.admin ? '<span class="text-yellow-400">Sí</span>' : '<span class="text-gray-500">No</span>'}</td>
            </tr>
        `).join("");
    } catch (err) {
        tbody.innerHTML = `<tr><td colspan="5" class="text-red-400 text-center">${err.message}</td></tr>`;
    }
}

async function loadOrders() {
    const tbody = document.getElementById("orders-table-body");
    try {
        const res = await fetch(`${API}/ordenes/all`, {
            headers: { "Authorization": `Bearer ${token}` }
        });
        if (!res.ok) throw new Error("Error al cargar órdenes");
        const orders = await res.json();
        tbody.innerHTML = orders.map(o => `
            <tr class="text-white">
                <td>${o.id}</td>
                <td class="text-white font-mono">${o.folio}</td>
                <td class="text-white font-mono">${o.cliente_id}</td>
                <td class="text-white font-mono">${o.direccion_envio}</td>
                <td class="text-white font-mono">${o.fecha_orden}</td>
                <td class="text-green-400 font-medium">$${Number(o.total).toFixed(2)}</td>
            </tr>
        `).join("");
    } catch (err) {
        tbody.innerHTML = `<tr><td colspan="6" class="text-red-400 text-center">${err.message}</td></tr>`;
    }
}

function connectWebSocket() {
    if (!token) return;
    if (ws && ws.readyState === WebSocket.OPEN) return;

    ws = new WebSocket(`${WS_URL}?token=${token}`);

    ws.onopen = () => {
        if (!userData.admin) {
            appendChatMessage("system", "Conectado al chat. Escribe 'ayuda' para hablar con soporte.");
        }
    };

    ws.onmessage = (event) => {
        if (userData.admin) {
            try {
                const msg = JSON.parse(event.data);
                handleAdminMessage(msg);
            } catch (e) {
                appendAdminChatMessage("sistema", event.data);
            }
        } else {
            appendChatMessage("bot", event.data);
        }
    };

    ws.onclose = (event) => {
        if (!userData.admin) {
            appendChatMessage("system", `Desconectado (Código: ${event.code})`);
        }
        ws = null;
    };

    ws.onerror = () => {
        ws = null;
    };
}

function toggleChat() {
    const chatBox = document.getElementById("chat-box");
    chatBox.classList.toggle("active");
}

function sendChatMessage() {
    const input = document.getElementById("chat-input");
    const msg = input.value.trim();
    if (!msg || !ws || ws.readyState !== WebSocket.OPEN) return;

    ws.send(msg);
    appendChatMessage("user", msg);
    input.value = "";
}

function appendChatMessage(type, text) {
    const container = document.getElementById("chat-messages");
    const div = document.createElement("div");
    div.className = `chat-msg ${type}`;
    div.textContent = text;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function handleAdminMessage(msg) {
    if (msg.type === "new_support") {
        const userId = msg.user_id;
        if (!adminSupportUsers[userId]) {
            adminSupportUsers[userId] = { email: msg.email, messages: [] };
        }
        adminSupportUsers[userId].messages.push({ from: "sistema", text: `${msg.email} solicitó soporte.` });
        renderSupportUsersList();
    } else if (msg.type === "support_message") {
        const userId = msg.user_id;
        if (!adminSupportUsers[userId]) {
            adminSupportUsers[userId] = { email: msg.email, messages: [] };
        }
        adminSupportUsers[userId].messages.push({ from: "usuario", text: msg.content });
        renderSupportUsersList();
        if (adminSelectedUser === userId) {
            renderAdminChat();
        }
    } else if (msg.type === "support_ended") {
        const userId = msg.user_id;
        delete adminSupportUsers[userId];
        if (adminSelectedUser === userId) {
            adminSelectedUser = null;
            renderAdminChat();
        }
        renderSupportUsersList();
    }
}

function renderSupportUsersList() {
    const container = document.getElementById("support-users-list");
    const userIds = Object.keys(adminSupportUsers);

    if (userIds.length === 0) {
        container.innerHTML = `<p class="text-gray-500 text-xs">No hay solicitudes de soporte.</p>`;
        return;
    }

    container.innerHTML = userIds.map(uid => {
        const u = adminSupportUsers[uid];
        const isActive = adminSelectedUser == uid;
        return `
            <button onclick="selectSupportUser(${uid})" class="support-user-btn w-full text-left bg-darker border border-indigo-900/50 rounded-lg px-3 py-2 text-sm transition hover:border-indigo-500 ${isActive ? 'active-chat' : ''}">
                <span class="text-gray-300">${u.email}</span>
                <span class="text-gray-500 text-xs block">ID: ${uid}</span>
            </button>
        `;
    }).join("");
}

function selectSupportUser(userId) {
    adminSelectedUser = userId;
    renderSupportUsersList();
    renderAdminChat();
}

function renderAdminChat() {
    const container = document.getElementById("admin-chat-messages");
    const targetLabel = document.getElementById("admin-chat-target");

    if (!adminSelectedUser || !adminSupportUsers[adminSelectedUser]) {
        container.innerHTML = `<p class="text-gray-500 text-xs text-center">Selecciona un usuario para ver la conversación.</p>`;
        targetLabel.textContent = "";
        return;
    }

    const user = adminSupportUsers[adminSelectedUser];
    targetLabel.textContent = `- ${user.email}`;

    container.innerHTML = user.messages.map(m => {
        if (m.from === "sistema") {
            return `<div class="text-xs text-indigo-400 text-center italic">${m.text}</div>`;
        } else if (m.from === "usuario") {
            return `<div class="bg-indigo-900/30 rounded-lg px-3 py-2 text-sm text-gray-300 max-w-[80%]">${m.text}</div>`;
        } else {
            return `<div class="bg-indigo-600/30 rounded-lg px-3 py-2 text-sm text-indigo-200 max-w-[80%] ml-auto">${m.text}</div>`;
        }
    }).join("");

    container.scrollTop = container.scrollHeight;
}

function sendAdminReply() {
    const input = document.getElementById("admin-chat-input");
    const msg = input.value.trim();
    if (!msg || !ws || ws.readyState !== WebSocket.OPEN || !adminSelectedUser) return;

    const payload = JSON.stringify({
        target_user_id: adminSelectedUser,
        content: msg
    });
    ws.send(payload);

    if (adminSupportUsers[adminSelectedUser]) {
        adminSupportUsers[adminSelectedUser].messages.push({ from: "admin", text: msg });
        renderAdminChat();
    }

    input.value = "";
}

function endSupport() {
    if (!ws || ws.readyState !== WebSocket.OPEN || !adminSelectedUser) return;

    const payload = JSON.stringify({
        type: "end_support",
        target_user_id: adminSelectedUser
    });
    ws.send(payload);
}

function appendAdminChatMessage(from, text) {
    const container = document.getElementById("admin-chat-messages");
    const div = document.createElement("div");
    div.className = "text-xs text-gray-500 text-center";
    div.textContent = text;
    container.appendChild(div);
}