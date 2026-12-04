/**
 * Navdurga Selection POS — Billing Screen Engine
 */

let cart = [];
let selectedCustomer = null;
let posSettings = null;
let currentPaymentMethod = 'cash';

function initPOS(settings) {
    posSettings = settings;

    // Search input handlers
    const searchInput = document.getElementById('posSearch');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const query = this.value.trim();
            if (query.length >= 2) {
                searchProducts(query);
            } else if (query.length === 0) {
                resetProductGrid();
            }
        });
        searchInput.addEventListener('keydown', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                // Barcode exact match lookup
                const barcode = this.value.trim();
                if (barcode) {
                    lookupBarcode(barcode);
                }
            }
        });
        searchInput.focus();
    }

    // Category button filter trigger
    document.querySelectorAll('.cat-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            document.querySelectorAll('.cat-btn').forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            filterByCategory(this.dataset.cat);
        });
    });

    // Discount input triggers
    const discInput = document.getElementById('billDiscount');
    const discType = document.getElementById('discountType');
    if (discInput) {
        discInput.addEventListener('input', calculateTotals);
    }
    if (discType) {
        discType.addEventListener('change', calculateTotals);
    }

    // Keyboard shortcuts
    window.addEventListener('keydown', function(e) {
        if (e.key === 'F2') {
            e.preventDefault();
            if (searchInput) searchInput.focus();
        }
    });
}

function searchProducts(query) {
    fetch(`/products/api/search?q=${encodeURIComponent(query)}`)
        .then(res => res.json())
        .then(products => {
            renderProductGrid(products);
        });
}

function lookupBarcode(barcode) {
    fetch(`/products/api/barcode/${encodeURIComponent(barcode)}`)
        .then(res => {
            if (!res.ok) throw new Error();
            return res.json();
        })
        .then(product => {
            addProductToCart(product);
            document.getElementById('posSearch').value = '';
        })
        .catch(() => {
            // No exact barcode found, let the normal search do name lookup
        });
}

function resetProductGrid() {
    filterByCategory('');
}

function filterByCategory(catId) {
    const cards = document.querySelectorAll('.pos-product-card');
    cards.forEach(card => {
        if (catId === '' || card.dataset.cat === catId) {
            card.style.display = 'flex';
        } else {
            card.style.display = 'none';
        }
    });
}

function renderProductGrid(products) {
    const grid = document.getElementById('productGrid');
    grid.innerHTML = '';
    products.forEach(p => {
        const card = document.createElement('div');
        card.className = `pos-product-card ${p.stock_quantity <= 5 ? 'low-stock' : ''}`;
        card.dataset.id = p.id;
        card.dataset.name = p.name;
        card.dataset.price = p.selling_price;
        card.dataset.gst = p.gst_percent;
        card.dataset.stock = p.stock_quantity;
        card.onclick = () => addProductToCart(p);

        let imgHtml = p.image ? `<img src="/static/uploads/products/${p.image}">` : `<div class="pos-no-img"><i class="fas fa-tshirt"></i></div>`;
        card.innerHTML = `
            <div class="pos-product-img">
                ${imgHtml}
                <div class="stock-badge ${p.stock_quantity === 0 ? 'out' : ''}">${p.stock_quantity}</div>
            </div>
            <div class="pos-product-info">
                <div class="pos-product-name">${p.name}</div>
                <div class="pos-product-meta">${p.size || ''} ${p.color || ''}</div>
                <div class="pos-product-price">₹${p.selling_price.toFixed(2)}</div>
            </div>
        `;
        grid.appendChild(card);
    });
}

function addToCart(cardEl) {
    const product = {
        id: parseInt(cardEl.dataset.id),
        name: cardEl.dataset.name,
        selling_price: parseFloat(cardEl.dataset.price),
        gst_percent: parseFloat(cardEl.dataset.gst),
        stock_quantity: parseInt(cardEl.dataset.stock)
    };
    addProductToCart(product);
}

function addProductToCart(product) {
    const existing = cart.find(item => item.product_id === product.id);
    if (existing) {
        if (existing.quantity >= product.stock_quantity) {
            alert('Cannot add more. Insufficient stock.');
            return;
        }
        existing.quantity++;
    } else {
        if (product.stock_quantity <= 0) {
            alert('Product is out of stock.');
            return;
        }
        cart.push({
            product_id: product.id,
            name: product.name,
            selling_price: product.selling_price,
            gst_percent: product.gst_percent,
            quantity: 1,
            discount: 0,
            discount_type: 'fixed'
        });
    }
    renderCart();
}

function changeQty(index, delta) {
    const item = cart[index];
    const card = document.querySelector(`.pos-product-card[data-id="${item.product_id}"]`);
    const maxStock = card ? parseInt(card.dataset.stock) : 999;

    if (item.quantity + delta > maxStock) {
        alert('Insufficient stock.');
        return;
    }

    item.quantity += delta;
    if (item.quantity <= 0) {
        cart.splice(index, 1);
    }
    renderCart();
}

function openItemDiscountModal(index) {
    document.getElementById('discItemIndex').value = index;
    document.getElementById('itemDiscType').value = cart[index].discount_type;
    document.getElementById('itemDiscValue').value = cart[index].discount;
    new bootstrap.Modal(document.getElementById('itemDiscountModal')).show();
}

function applyItemDiscount() {
    const index = parseInt(document.getElementById('discItemIndex').value);
    const value = parseFloat(document.getElementById('itemDiscValue').value) || 0;
    const type = document.getElementById('itemDiscType').value;

    cart[index].discount = value;
    cart[index].discount_type = type;

    bootstrap.Modal.getInstance(document.getElementById('itemDiscountModal')).hide();
    renderCart();
}

function renderCart() {
    const container = document.getElementById('cartItems');
    const empty = document.getElementById('cartEmpty');

    if (cart.length === 0) {
        container.innerHTML = '';
        container.appendChild(empty);
        calculateTotals();
        return;
    }

    if (empty) empty.remove();
    container.innerHTML = '';

    cart.forEach((item, index) => {
        const lineTotal = calculateLineTotal(item);
        const div = document.createElement('div');
        div.className = 'cart-item';
        div.innerHTML = `
            <div class="cart-item-info">
                <div class="cart-item-name">${item.name}</div>
                <div class="cart-item-price">
                    ₹${item.selling_price.toFixed(2)}
                    ${item.discount > 0 ? `<span class="text-danger small ms-2">Disc: ${item.discount_type === 'fixed' ? '₹' : ''}${item.discount}${item.discount_type === 'percent' ? '%' : ''}</span>` : ''}
                </div>
            </div>
            <div class="cart-item-qty-controls">
                <button class="qty-btn" onclick="changeQty(${index}, -1)">-</button>
                <span class="qty-val">${item.quantity}</span>
                <button class="qty-btn" onclick="changeQty(${index}, 1)">+</button>
            </div>
            <div class="cart-item-total">₹${lineTotal.toFixed(2)}</div>
            <button class="btn btn-xs btn-outline-danger me-1" onclick="cart.splice(${index}, 1); renderCart();"><i class="fas fa-trash"></i></button>
            <button class="btn btn-xs btn-outline-warning" onclick="openItemDiscountModal(${index})"><i class="fas fa-percent"></i></button>
        `;
        container.appendChild(div);
    });

    calculateTotals();
}

function calculateLineTotal(item) {
    const qty = item.quantity;
    const price = item.selling_price;
    let disc = item.discount;
    if (item.discount_type === 'percent') {
        disc = price * qty * (disc / 100);
    }
    const net = (price * qty) - disc;
    const tax = net * (item.gst_percent / 100);
    return net + tax;
}

function calculateTotals() {
    let subtotal = 0;
    let productDiscount = 0;
    let gstAmount = 0;

    cart.forEach(item => {
        const qty = item.quantity;
        const price = item.selling_price;
        let disc = item.discount;
        if (item.discount_type === 'percent') {
            disc = price * qty * (disc / 100);
        }
        subtotal += price * qty;
        productDiscount += disc;

        const net = (price * qty) - disc;
        gstAmount += net * (item.gst_percent / 100);
    });

    // Bill-level discount
    const billDiscVal = parseFloat(document.getElementById('billDiscount').value) || 0;
    const billDiscType = document.getElementById('discountType').value;
    let billDiscount = billDiscVal;

    if (billDiscType === 'percent') {
        billDiscount = (subtotal - productDiscount) * (billDiscVal / 100);
    }

    // Toggle discount reason dropdown
    const reasonRow = document.getElementById('discReasonRow');
    if (billDiscVal > 0 && reasonRow) {
        reasonRow.style.display = 'flex';
    } else if (reasonRow) {
        reasonRow.style.display = 'none';
    }

    const totalDisc = productDiscount + billDiscount;
    const netTaxable = subtotal - totalDisc;
    const cgst = gstAmount / 2;
    const sgst = gstAmount / 2;
    const grandTotal = netTaxable + gstAmount;

    // Display
    document.getElementById('subtotalDisplay').innerText = '₹' + subtotal.toFixed(2);
    if (productDiscount > 0) {
        document.getElementById('productDiscRow').style.display = 'flex';
        document.getElementById('productDiscDisplay').innerText = '-₹' + productDiscount.toFixed(2);
    } else {
        document.getElementById('productDiscRow').style.display = 'none';
    }
    document.getElementById('cgstDisplay').innerText = '₹' + cgst.toFixed(2);
    document.getElementById('sgstDisplay').innerText = '₹' + sgst.toFixed(2);
    document.getElementById('grandTotalDisplay').innerText = '₹' + grandTotal.toFixed(2);
    document.getElementById('chargeAmount').innerText = '₹' + grandTotal.toFixed(2);

    calculateChange();
}

function selectPayment(method, btn) {
    currentPaymentMethod = method;
    document.querySelectorAll('.pay-method-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');

    // Toggle sections
    document.getElementById('cashPaymentSection').style.display = method === 'cash' ? 'block' : 'none';
    document.getElementById('splitPaymentSection').style.display = method === 'split' ? 'block' : 'none';

    calculateChange();
}

function calculateChange() {
    const totalText = document.getElementById('grandTotalDisplay').innerText.replace('₹', '');
    const grandTotal = parseFloat(totalText) || 0;

    if (currentPaymentMethod === 'cash') {
        const received = parseFloat(document.getElementById('cashReceived').value) || 0;
        const change = Math.max(0, received - grandTotal);
        document.getElementById('changeDisplay').innerText = '₹' + change.toFixed(2);
    } else {
        document.getElementById('changeDisplay').innerText = '₹0.00';
    }
}

// Customer Select Modal
function openCustomerModal() {
    new bootstrap.Modal(document.getElementById('customerModal')).show();
}

function searchCustomers() {
    const q = document.getElementById('custSearchInput').value.trim();
    if (!q) return;

    fetch(`/customers/api/search?q=${encodeURIComponent(q)}`)
        .then(res => res.json())
        .then(customers => {
            const container = document.getElementById('custSearchResults');
            container.innerHTML = '';
            customers.forEach(c => {
                const div = document.createElement('div');
                div.className = 'p-2 border-bottom cursor-pointer list-group-item-action';
                div.innerHTML = `<strong>${c.name}</strong> - ${c.phone}`;
                div.onclick = () => setCustomer(c);
                container.appendChild(div);
            });
        });
}

function setCustomer(customer) {
    selectedCustomer = customer;
    document.getElementById('customerName').innerText = customer.name;
    document.getElementById('customerPhone').innerText = customer.phone;
    bootstrap.Modal.getInstance(document.getElementById('customerModal')).hide();
    if (submitAfterSelect) {
        submitAfterSelect = false;
        processSale();
    }
}

function setWalkInAndSubmit() {
    selectedCustomer = { id: null, name: 'Walk-in Customer', phone: '' };
    document.getElementById('customerName').innerText = 'Walk-in Customer';
    document.getElementById('customerPhone').innerText = '';
    bootstrap.Modal.getInstance(document.getElementById('customerModal')).hide();
    if (submitAfterSelect) {
        submitAfterSelect = false;
        processSale();
    }
}

function saveCustomer() {
    const name = document.getElementById('newCustName').value.trim();
    const phone = document.getElementById('newCustPhone').value.trim();
    const addr = document.getElementById('newCustAddr').value.trim();

    if (!name) {
        alert('Name is required.');
        return;
    }

    const data = new FormData();
    data.append('name', name);
    data.append('phone', phone);
    data.append('address', addr);
    data.append('csrf_token', posSettings.csrfToken);

    fetch('/customers/add', {
        method: 'POST',
        body: data
    })
    .then(res => res.json())
    .then(customer => {
        setCustomer(customer);
    })
    .catch(() => alert('Failed to save customer.'));
}

function clearCart() {
    if (confirm('Clear shopping cart?')) {
        cart = [];
        renderCart();
    }
}

let submitAfterSelect = false;

// Process Sale Checkout API call
function processSale() {
    if (cart.length === 0) {
        alert('Cart is empty.');
        return;
    }

    if (!selectedCustomer) {
        submitAfterSelect = true;
        openCustomerModal();
        return;
    }

    const totalText = document.getElementById('grandTotalDisplay').innerText.replace('₹', '');
    const grandTotal = parseFloat(totalText) || 0;

    // Check discount limit authorizations
    const billDiscVal = parseFloat(document.getElementById('billDiscount').value) || 0;
    const billDiscType = document.getElementById('discountType').value;
    let billDiscountPercent = billDiscVal;

    if (billDiscType === 'fixed') {
        let sub = 0; cart.forEach(i => sub += i.selling_price * i.quantity);
        billDiscountPercent = (billDiscVal / sub) * 100;
    }

    if (posSettings.userRole === 'Cashier' && billDiscountPercent > posSettings.cashierMaxDiscount) {
        alert(`Discount exceeds Cashier limit of ${posSettings.cashierMaxDiscount}%. Admin approval required.`);
        return;
    }

    let paidAmount = grandTotal;
    let cashAmt = 0, upiAmt = 0, cardAmt = 0;

    if (currentPaymentMethod === 'cash') {
        const received = parseFloat(document.getElementById('cashReceived').value) || 0;
        if (received < grandTotal) {
            alert('Received cash is less than grand total.');
            return;
        }
        paidAmount = received;
        cashAmt = grandTotal;
    } else if (currentPaymentMethod === 'upi') {
        upiAmt = grandTotal;
    } else if (currentPaymentMethod === 'card') {
        cardAmt = grandTotal;
    } else if (currentPaymentMethod === 'split') {
        cashAmt = parseFloat(document.getElementById('splitCash').value) || 0;
        upiAmt = parseFloat(document.getElementById('splitUpi').value) || 0;
        cardAmt = parseFloat(document.getElementById('splitCard').value) || 0;

        if (cashAmt + upiAmt + cardAmt < grandTotal) {
            alert('Split payments do not cover the grand total.');
            return;
        }
        paidAmount = cashAmt + upiAmt + cardAmt;
    }

    const payload = {
        customer_id: selectedCustomer.id,
        customer_name: selectedCustomer.name,
        customer_phone: selectedCustomer.phone,
        items: cart,
        payment_method: currentPaymentMethod,
        bill_discount: billDiscVal,
        discount_type: billDiscType,
        discount_reason: document.getElementById('discountReason') ? document.getElementById('discountReason').value : '',
        paid_amount: paidAmount,
        cash_amount: cashAmt,
        upi_amount: upiAmt,
        card_amount: cardAmt
    };

    fetch('/pos/create-sale', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': posSettings.csrfToken
        },
        body: JSON.stringify(payload)
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            alert(data.error);
            return;
        }

        // Show Success Modal
        document.getElementById('successInvoice').innerText = data.invoice_number;
        document.getElementById('successChange').innerText = '₹' + data.change_amount.toFixed(2);

        document.getElementById('printInvoiceBtn').onclick = () => {
            window.open(`/pos/invoice/${data.sale_id}`, '_blank');
        };

        new bootstrap.Modal(document.getElementById('successModal')).show();
    })
    .catch(() => alert('Transaction processing failed.'));
}

function newSale() {
    cart = [];
    selectedCustomer = null;
    document.getElementById('customerName').innerText = 'Walk-in Customer';
    document.getElementById('customerPhone').innerText = '';
    document.getElementById('billDiscount').value = '0';
    document.getElementById('cashReceived').value = '0';
    renderCart();
    bootstrap.Modal.getInstance(document.getElementById('successModal')).hide();
    document.getElementById('posSearch').focus();
}
