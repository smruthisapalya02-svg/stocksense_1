/**
 * STOCKSENSE - INVENTORY DATATABLE, LIVE SEARCH, FILTERING, PAGINATION & CRUD CONTROLLER
 */

let allProducts = [];
let filteredProducts = [];
let currentPage = 1;
let rowsPerPage = 25;
let currentSortColumn = "Product_ID";
let currentSortOrder = "asc";

document.addEventListener("DOMContentLoaded", () => {
  if (typeof initialInventoryRows !== "undefined") {
    allProducts = [...initialInventoryRows];
    filteredProducts = [...allProducts];
    initInventoryTable();
    initCrudHandlers();
  }
});

// ============================================================
// INITIALIZE TABLE & LISTENERS
// ============================================================
function initInventoryTable() {
  const searchInput = document.getElementById("invSearchInput");
  const categoryFilter = document.getElementById("invCategoryFilter");
  const supplierFilter = document.getElementById("invSupplierFilter");
  const warehouseFilter = document.getElementById("invWarehouseFilter");
  const statusFilter = document.getElementById("invStatusFilter");
  const rowsPerPageSelect = document.getElementById("invRowsPerPage");

  if (searchInput) {
    searchInput.addEventListener("input", () => {
      currentPage = 1;
      applyFilters();
    });
  }

  if (categoryFilter) {
    categoryFilter.addEventListener("change", () => {
      currentPage = 1;
      applyFilters();
    });
  }

  if (supplierFilter) {
    supplierFilter.addEventListener("change", () => {
      currentPage = 1;
      applyFilters();
    });
  }

  if (warehouseFilter) {
    warehouseFilter.addEventListener("change", () => {
      currentPage = 1;
      applyFilters();
    });
  }

  if (statusFilter) {
    statusFilter.addEventListener("change", () => {
      currentPage = 1;
      applyFilters();
    });
  }

  if (rowsPerPageSelect) {
    rowsPerPageSelect.addEventListener("change", (e) => {
      rowsPerPage = parseInt(e.target.value, 10);
      currentPage = 1;
      renderTable();
    });
  }

  // Header Sort Listeners
  document.querySelectorAll(".data-table th[data-sort]").forEach((th) => {
    th.style.cursor = "pointer";
    th.addEventListener("click", () => {
      const column = th.getAttribute("data-sort");
      if (currentSortColumn === column) {
        currentSortOrder = currentSortOrder === "asc" ? "desc" : "asc";
      } else {
        currentSortColumn = column;
        currentSortOrder = "asc";
      }
      sortProducts();
      renderTable();
    });
  });

  applyFilters();
}

// ============================================================
// FILTERING & SEARCH
// ============================================================
function applyFilters() {
  const searchTerm = (document.getElementById("invSearchInput")?.value || "").toLowerCase().trim();
  const category = (document.getElementById("invCategoryFilter")?.value || "").trim();
  const supplier = (document.getElementById("invSupplierFilter")?.value || "").trim();
  const warehouse = (document.getElementById("invWarehouseFilter")?.value || "").trim();
  const status = (document.getElementById("invStatusFilter")?.value || "").trim();

  filteredProducts = allProducts.filter((p) => {
    // Search match
    const matchSearch =
      !searchTerm ||
      (p.Product_ID && p.Product_ID.toLowerCase().includes(searchTerm)) ||
      (p.Product_Name && p.Product_Name.toLowerCase().includes(searchTerm)) ||
      (p.Category && p.Category.toLowerCase().includes(searchTerm)) ||
      (p.Supplier && p.Supplier.toLowerCase().includes(searchTerm)) ||
      (p.Warehouse_Location && p.Warehouse_Location.toLowerCase().includes(searchTerm));

    // Category match
    const matchCategory = !category || p.Category === category;

    // Supplier match
    const matchSupplier = !supplier || p.Supplier === supplier;

    // Warehouse match
    const matchWarehouse = !warehouse || p.Warehouse_Location === warehouse;

    // Status match
    const matchStatus = !status || p.Stock_Status === status;

    return matchSearch && matchCategory && matchSupplier && matchWarehouse && matchStatus;
  });

  sortProducts();
  renderTable();
}

// ============================================================
// SORTING
// ============================================================
function sortProducts() {
  filteredProducts.sort((a, b) => {
    let valA = a[currentSortColumn] ?? "";
    let valB = b[currentSortColumn] ?? "";

    const numA = parseFloat(valA);
    const numB = parseFloat(valB);

    if (!isNaN(numA) && !isNaN(numB)) {
      return currentSortOrder === "asc" ? numA - numB : numB - numA;
    }

    valA = valA.toString().toLowerCase();
    valB = valB.toString().toLowerCase();

    if (valA < valB) return currentSortOrder === "asc" ? -1 : 1;
    if (valA > valB) return currentSortOrder === "asc" ? 1 : -1;
    return 0;
  });
}

// ============================================================
// RENDER TABLE ROWS & PAGINATION
// ============================================================
function renderTable() {
  const tbody = document.getElementById("inventoryTableBody");
  if (!tbody) return;

  const totalItems = filteredProducts.length;
  const totalPages = Math.ceil(totalItems / rowsPerPage) || 1;

  if (currentPage > totalPages) currentPage = totalPages;
  if (currentPage < 1) currentPage = 1;

  const startIndex = (currentPage - 1) * rowsPerPage;
  const endIndex = Math.min(startIndex + rowsPerPage, totalItems);
  const pageItems = filteredProducts.slice(startIndex, endIndex);

  if (pageItems.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="12" style="text-align:center; padding: 40px; color: var(--text-muted);">
          <i class="fa-solid fa-box-open" style="font-size: 32px; margin-bottom: 12px; display: block; color: var(--text-light);"></i>
          <strong>No matching products found.</strong>
          <p style="font-size: 12px; margin-top: 4px;">Try adjusting your search keywords or resetting filters.</p>
        </td>
      </tr>
    `;
  } else {
    tbody.innerHTML = pageItems
      .map((p) => {
        const qty = parseInt(p.Quantity, 10) || 0;
        const reorder = parseInt(p.Reorder_Level, 10) || 0;
        const isLow = qty <= reorder || p.Stock_Status === "Low Stock";

        const statusBadge = isLow
          ? `<span class="badge badge-low-stock"><i class="fa-solid fa-triangle-exclamation"></i> Low Stock</span>`
          : `<span class="badge badge-in-stock"><i class="fa-solid fa-check"></i> In Stock</span>`;

        const uPrice = parseFloat(p.Unit_Price) || 0;
        const sPrice = parseFloat(p.Selling_Price) || 0;

        return `
          <tr>
            <td class="font-mono fw-bold">${p.Product_ID}</td>
            <td class="fw-bold">${p.Product_Name}</td>
            <td><span class="badge badge-info-pill">${p.Category}</span></td>
            <td>${p.Supplier}</td>
            <td>
              <strong style="color: ${isLow ? 'var(--danger)' : 'var(--text-main)'}; font-size: 14px;">${qty}</strong>
              <small style="color: var(--text-muted); font-size: 11px;"> / Min: ${reorder}</small>
            </td>
            <td>₹${uPrice.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>
            <td>₹${sPrice.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>
            <td>${statusBadge}</td>
            <td><span class="badge badge-secondary" style="background:#f1f5f9; color:#475569; border:1px solid #cbd5e1;">📍 ${p.Warehouse_Location}</span></td>
            <td><small class="font-mono">${p.Expiry_Date || "-"}</small></td>
            <td style="white-space: nowrap; text-align: right;">
              <button class="btn btn-sm btn-secondary" onclick="openStockModal('${p.Product_ID}', 'in')" title="Stock In">
                <i class="fa-solid fa-plus" style="color: var(--success);"></i>
              </button>
              <button class="btn btn-sm btn-secondary" onclick="openStockModal('${p.Product_ID}', 'out')" title="Stock Out">
                <i class="fa-solid fa-minus" style="color: var(--warning);"></i>
              </button>
              <button class="btn btn-sm btn-secondary" onclick="openEditModal('${p.Product_ID}')" title="Edit Product">
                <i class="fa-solid fa-pen-to-square" style="color: var(--primary);"></i>
              </button>
              <button class="btn btn-sm btn-secondary" onclick="openDeleteModal('${p.Product_ID}', '${p.Product_Name.replace(/'/g, "\\'")}')" title="Delete Product">
                <i class="fa-solid fa-trash-can" style="color: var(--danger);"></i>
              </button>
            </td>
          </tr>
        `;
      })
      .join("");
  }

  // Update Pagination Info
  const countDisplay = document.getElementById("invShowingCount");
  if (countDisplay) {
    if (totalItems === 0) {
      countDisplay.textContent = "Showing 0 of 0 products";
    } else {
      countDisplay.textContent = `Showing ${startIndex + 1} to ${endIndex} of ${totalItems} products`;
    }
  }

  renderPaginationControls(totalPages);
}

// ============================================================
// PAGINATION BUTTON CONTROLS
// ============================================================
function renderPaginationControls(totalPages) {
  const container = document.getElementById("invPaginationControls");
  if (!container) return;

  let html = `
    <button class="page-btn" onclick="changePage(1)" ${currentPage === 1 ? "disabled" : ""}>
      <i class="fa-solid fa-angles-left"></i>
    </button>
    <button class="page-btn" onclick="changePage(${currentPage - 1})" ${currentPage === 1 ? "disabled" : ""}>
      <i class="fa-solid fa-chevron-left"></i> Prev
    </button>
  `;

  // Determine window of page numbers
  const maxButtons = 5;
  let startP = Math.max(1, currentPage - 2);
  let endP = Math.min(totalPages, startP + maxButtons - 1);
  if (endP - startP < maxButtons - 1) {
    startP = Math.max(1, endP - maxButtons + 1);
  }

  for (let i = startP; i <= endP; i++) {
    html += `
      <button class="page-btn ${i === currentPage ? "active" : ""}" onclick="changePage(${i})">
        ${i}
      </button>
    `;
  }

  html += `
    <button class="page-btn" onclick="changePage(${currentPage + 1})" ${currentPage === totalPages ? "disabled" : ""}>
      Next <i class="fa-solid fa-chevron-right"></i>
    </button>
    <button class="page-btn" onclick="changePage(${totalPages})" ${currentPage === totalPages ? "disabled" : ""}>
      <i class="fa-solid fa-angles-right"></i>
    </button>
  `;

  container.innerHTML = html;
}

function changePage(page) {
  currentPage = page;
  renderTable();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ============================================================
// CRUD FORM SUBMISSIONS & MODAL HANDLERS
// ============================================================
function initCrudHandlers() {
  // Add Product Form
  const addForm = document.getElementById("addProductForm");
  if (addForm) {
    addForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const formData = new FormData(addForm);
      const dataObj = Object.fromEntries(formData.entries());

      try {
        const res = await fetch("/api/products/add", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(dataObj),
        });
        const result = await res.json();

        if (result.success) {
          showToast("success", "Product Added", result.message);
          closeModal("addProductModal");
          addForm.reset();
          allProducts.unshift(result.product);
          applyFilters();
        } else {
          showToast("error", "Failed to Add", result.message);
        }
      } catch (err) {
        showToast("error", "Server Error", err.message);
      }
    });
  }

  // Edit Product Form
  const editForm = document.getElementById("editProductForm");
  if (editForm) {
    editForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const formData = new FormData(editForm);
      const dataObj = Object.fromEntries(formData.entries());
      const productId = dataObj.Product_ID;

      try {
        const res = await fetch(`/api/products/edit/${productId}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(dataObj),
        });
        const result = await res.json();

        if (result.success) {
          showToast("success", "Product Updated", result.message);
          closeModal("editProductModal");
          const idx = allProducts.findIndex((p) => p.Product_ID === productId);
          if (idx !== -1) {
            allProducts[idx] = result.product;
          }
          applyFilters();
        } else {
          showToast("error", "Failed to Update", result.message);
        }
      } catch (err) {
        showToast("error", "Server Error", err.message);
      }
    });
  }

  // Stock Adjustment Form
  const stockForm = document.getElementById("stockAdjustForm");
  if (stockForm) {
    stockForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const formData = new FormData(stockForm);
      const dataObj = Object.fromEntries(formData.entries());
      const actionType = dataObj.action_type; // 'in' or 'out'
      const endpoint = actionType === "in" ? "/api/products/stock-in" : "/api/products/stock-out";

      try {
        const res = await fetch(endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(dataObj),
        });
        const result = await res.json();

        if (result.success) {
          showToast("success", actionType === "in" ? "Stock Received" : "Stock Dispatched", result.message);
          closeModal("stockAdjustModal");
          stockForm.reset();
          const idx = allProducts.findIndex((p) => p.Product_ID === dataObj.Product_ID);
          if (idx !== -1) {
            allProducts[idx] = result.product;
          }
          applyFilters();
        } else {
          showToast("error", "Adjustment Failed", result.message);
        }
      } catch (err) {
        showToast("error", "Server Error", err.message);
      }
    });
  }

  // Delete Confirm Button
  const confirmDeleteBtn = document.getElementById("confirmDeleteBtn");
  if (confirmDeleteBtn) {
    confirmDeleteBtn.addEventListener("click", async () => {
      const productId = confirmDeleteBtn.getAttribute("data-target-id");
      if (!productId) return;

      try {
        const res = await fetch(`/api/products/delete/${productId}`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
        });
        const result = await res.json();

        if (result.success) {
          showToast("success", "Product Deleted", result.message);
          closeModal("deleteConfirmModal");
          allProducts = allProducts.filter((p) => p.Product_ID !== productId);
          applyFilters();
        } else {
          showToast("error", "Delete Failed", result.message);
        }
      } catch (err) {
        showToast("error", "Server Error", err.message);
      }
    });
  }
}

// ============================================================
// OPEN MODAL HELPERS (EDIT, DELETE, STOCK IN/OUT)
// ============================================================
function openEditModal(productId) {
  const product = allProducts.find((p) => p.Product_ID === productId);
  if (!product) return;

  document.getElementById("edit_Product_ID").value = product.Product_ID;
  document.getElementById("edit_Product_Name").value = product.Product_Name || "";
  document.getElementById("edit_Category").value = product.Category || "";
  document.getElementById("edit_Supplier").value = product.Supplier || "";
  document.getElementById("edit_Warehouse_Location").value = product.Warehouse_Location || "";
  document.getElementById("edit_Quantity").value = product.Quantity || 0;
  document.getElementById("edit_Unit_Price").value = product.Unit_Price || 0;
  document.getElementById("edit_Selling_Price").value = product.Selling_Price || 0;
  document.getElementById("edit_Reorder_Level").value = product.Reorder_Level || 10;
  document.getElementById("edit_Purchase_Date").value = product.Purchase_Date || "";
  document.getElementById("edit_Expiry_Date").value = product.Expiry_Date || "";

  openModal("editProductModal");
}

function openDeleteModal(productId, productName) {
  const modalDesc = document.getElementById("deleteModalDesc");
  const confirmBtn = document.getElementById("confirmDeleteBtn");

  if (modalDesc) {
    modalDesc.innerHTML = `Are you sure you want to permanently delete <strong>${productName}</strong> (ID: <code>${productId}</code>)? This operation cannot be undone.`;
  }
  if (confirmBtn) {
    confirmBtn.setAttribute("data-target-id", productId);
  }

  openModal("deleteConfirmModal");
}

function openStockModal(productId, actionType) {
  const product = allProducts.find((p) => p.Product_ID === productId);
  if (!product) return;

  const modalTitle = document.getElementById("stockModalTitle");
  const modalInfo = document.getElementById("stockModalInfo");
  const actionTypeInput = document.getElementById("stock_action_type");
  const pIdInput = document.getElementById("stock_Product_ID");
  const submitBtn = document.getElementById("stockSubmitBtn");

  pIdInput.value = product.Product_ID;
  actionTypeInput.value = actionType;

  if (actionType === "in") {
    modalTitle.innerHTML = `<i class="fa-solid fa-plus" style="color: var(--success);"></i> Stock In: Receive Goods`;
    modalInfo.innerHTML = `Receiving new inventory for <strong>${product.Product_Name}</strong> (${product.Product_ID}).<br>Current Stock: <strong>${product.Quantity} units</strong>.`;
    submitBtn.textContent = "Receive Stock";
    submitBtn.className = "btn btn-success";
  } else {
    modalTitle.innerHTML = `<i class="fa-solid fa-minus" style="color: var(--warning);"></i> Stock Out: Dispatch Items`;
    modalInfo.innerHTML = `Dispatching/selling units of <strong>${product.Product_Name}</strong> (${product.Product_ID}).<br>Available Stock: <strong>${product.Quantity} units</strong>.`;
    submitBtn.textContent = "Dispatch Stock";
    submitBtn.className = "btn btn-warning";
  }

  document.getElementById("stock_Quantity").value = 1;
  document.getElementById("stock_Quantity").max = actionType === "out" ? product.Quantity : 99999;

  openModal("stockAdjustModal");
}

function resetAllFilters() {
  document.getElementById("invSearchInput").value = "";
  document.getElementById("invCategoryFilter").value = "";
  document.getElementById("invSupplierFilter").value = "";
  document.getElementById("invWarehouseFilter").value = "";
  document.getElementById("invStatusFilter").value = "";
  currentPage = 1;
  applyFilters();
}
