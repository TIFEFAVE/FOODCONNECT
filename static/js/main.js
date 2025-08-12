// Food Connect - Main JavaScript Functions

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips if Bootstrap is available
    if (typeof bootstrap !== 'undefined') {
        var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
    
    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            if (alert.classList.contains('alert-success') || alert.classList.contains('alert-info')) {
                var bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        });
    }, 5000);
    
    // Add loading state to form submissions
    var forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.classList.add('loading');
                submitBtn.disabled = true;
            }
        });
    });
    
    // Confirm dialogs for delete actions
    var deleteLinks = document.querySelectorAll('a[href*="delete"]');
    deleteLinks.forEach(function(link) {
        link.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this item? This action cannot be undone.')) {
                e.preventDefault();
            }
        });
    });
    
    // Image preview for file uploads
    var imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
    imageInputs.forEach(function(input) {
        input.addEventListener('change', function(e) {
            var file = e.target.files[0];
            if (file) {
                var reader = new FileReader();
                reader.onload = function(e) {
                    var preview = document.getElementById(input.id + '-preview');
                    if (!preview) {
                        preview = document.createElement('img');
                        preview.id = input.id + '-preview';
                        preview.className = 'img-thumbnail mt-2';
                        preview.style.maxWidth = '200px';
                        preview.style.maxHeight = '200px';
                        input.parentNode.appendChild(preview);
                    }
                    preview.src = e.target.result;
                };
                reader.readAsDataURL(file);
            }
        });
    });
    
    // Highlight cart updates
    var cartElements = document.querySelectorAll('.cart-update');
    cartElements.forEach(function(element) {
        element.classList.add('cart-update');
        setTimeout(function() {
            element.classList.remove('cart-update');
        }, 500);
    });
    
    // Update cart count in navbar
    function updateCartCount() {
        var cartBadge = document.querySelector('.navbar .badge');
        var cartItems = document.querySelectorAll('[data-cart-item]');
        if (cartBadge && cartItems.length > 0) {
            var totalItems = 0;
            cartItems.forEach(function(item) {
                totalItems += parseInt(item.dataset.quantity || 1);
            });
            cartBadge.textContent = totalItems;
        }
    }
    
    // Call updateCartCount on page load
    updateCartCount();
    
    // Search functionality enhancement
    var searchInputs = document.querySelectorAll('input[name="search"]');
    searchInputs.forEach(function(input) {
        var searchForm = input.closest('form');
        var timeoutId;
        
        input.addEventListener('input', function() {
            clearTimeout(timeoutId);
            timeoutId = setTimeout(function() {
                if (input.value.length >= 2 || input.value.length === 0) {
                    searchForm.submit();
                }
            }, 500);
        });
    });
    
    // Quantity controls for menu items
    window.increaseQuantity = function(itemId) {
        var qtyInput = document.getElementById('qty-' + itemId);
        if (qtyInput) {
            var currentValue = parseInt(qtyInput.value);
            if (currentValue < 10) {
                qtyInput.value = currentValue + 1;
            }
        }
    };
    
    window.decreaseQuantity = function(itemId) {
        var qtyInput = document.getElementById('qty-' + itemId);
        if (qtyInput) {
            var currentValue = parseInt(qtyInput.value);
            if (currentValue > 1) {
                qtyInput.value = currentValue - 1;
            }
        }
    };
    
    window.addToCart = function(itemId) {
        var qtyInput = document.getElementById('qty-' + itemId);
        var quantity = qtyInput ? parseInt(qtyInput.value) : 1;
        
        // Show loading state
        var addButton = document.querySelector('[onclick="addToCart(' + itemId + ')"]');
        if (addButton) {
            addButton.classList.add('loading');
            addButton.disabled = true;
        }
        
        // Redirect to add to cart with quantity
        window.location.href = '/user/add-to-cart/' + itemId + '?quantity=' + quantity;
    };
    
    // POS System functionality
    if (document.getElementById('pos-form')) {
        window.cart = {};
        window.itemCounter = 0;
        
        // Add item to cart
        var posItems = document.querySelectorAll('.pos-item');
        posItems.forEach(function(button) {
            button.addEventListener('click', function() {
                var id = this.dataset.id;
                var name = this.dataset.name;
                var price = parseFloat(this.dataset.price);
                
                if (window.cart[id]) {
                    window.cart[id].quantity += 1;
                } else {
                    window.cart[id] = {
                        name: name,
                        price: price,
                        quantity: 1
                    };
                }
                
                updateCartDisplay();
            });
        });
        
        window.updateCartDisplay = function() {
            var cartItems = document.getElementById('cart-items');
            var cartFormItems = document.getElementById('cart-form-items');
            var totalAmount = document.getElementById('total-amount');
            var processSaleBtn = document.getElementById('process-sale-btn');
            
            if (Object.keys(window.cart).length === 0) {
                cartItems.innerHTML = '<p class="text-muted text-center">No items selected</p>';
                cartFormItems.innerHTML = '';
                totalAmount.textContent = 'CFA 0';
                processSaleBtn.disabled = true;
                return;
            }
            
            var html = '';
            var formHtml = '';
            var total = 0;
            var counter = 0;
            
            for (var id in window.cart) {
                var item = window.cart[id];
                var itemTotal = item.price * item.quantity;
                total += itemTotal;
                
                html += '<div class="d-flex justify-content-between align-items-center mb-2">' +
                       '<div><small>' + item.name + '</small><br>' +
                       '<strong>CFA ' + item.price.toFixed(0) + ' × ' + item.quantity + '</strong></div>' +
                       '<div>' +
                       '<button type="button" class="btn btn-sm btn-outline-danger" onclick="removeFromCart(\'' + id + '\')">' +
                       '<i class="fas fa-minus"></i></button> ' +
                       '<button type="button" class="btn btn-sm btn-outline-success" onclick="addToCartPOS(\'' + id + '\')">' +
                       '<i class="fas fa-plus"></i></button></div></div>';
                
                formHtml += '<input type="hidden" name="item_' + counter + '_id" value="' + id + '">' +
                           '<input type="hidden" name="item_' + counter + '_quantity" value="' + item.quantity + '">';
                counter++;
            }
            
            cartItems.innerHTML = html;
            cartFormItems.innerHTML = formHtml;
            totalAmount.textContent = 'CFA ' + total.toFixed(0);
            processSaleBtn.disabled = false;
        };
        
        window.addToCartPOS = function(id) {
            window.cart[id].quantity += 1;
            updateCartDisplay();
        };
        
        window.removeFromCart = function(id) {
            window.cart[id].quantity -= 1;
            if (window.cart[id].quantity <= 0) {
                delete window.cart[id];
            }
            updateCartDisplay();
        };
        
        window.clearCart = function() {
            window.cart = {};
            updateCartDisplay();
        };
    }
    
    // Order status updates
    var statusButtons = document.querySelectorAll('[data-order-status]');
    statusButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to update this order status?')) {
                e.preventDefault();
            }
        });
    });
    
    // Form validation enhancement
    var requiredFields = document.querySelectorAll('input[required], select[required], textarea[required]');
    requiredFields.forEach(function(field) {
        field.addEventListener('blur', function() {
            if (!this.value.trim()) {
                this.classList.add('is-invalid');
            } else {
                this.classList.remove('is-invalid');
                this.classList.add('is-valid');
            }
        });
        
        field.addEventListener('input', function() {
            if (this.classList.contains('is-invalid') && this.value.trim()) {
                this.classList.remove('is-invalid');
                this.classList.add('is-valid');
            }
        });
    });
    
    // Price formatting
    var priceInputs = document.querySelectorAll('input[type="number"][step="0.01"]');
    priceInputs.forEach(function(input) {
        input.addEventListener('blur', function() {
            if (this.value) {
                this.value = parseFloat(this.value).toFixed(2);
            }
        });
    });
    
    // Auto-capitalize names
    var nameInputs = document.querySelectorAll('input[name*="name"], input[name*="Name"]');
    nameInputs.forEach(function(input) {
        input.addEventListener('input', function() {
            var words = this.value.split(' ');
            for (var i = 0; i < words.length; i++) {
                if (words[i].length > 0) {
                    words[i] = words[i][0].toUpperCase() + words[i].slice(1).toLowerCase();
                }
            }
            this.value = words.join(' ');
        });
    });
    
    // Phone number formatting (US format)
    var phoneInputs = document.querySelectorAll('input[type="tel"]');
    phoneInputs.forEach(function(input) {
        input.addEventListener('input', function() {
            var value = this.value.replace(/\D/g, '');
            if (value.length >= 6) {
                value = value.substring(0, 3) + '-' + value.substring(3, 6) + '-' + value.substring(6, 10);
            } else if (value.length >= 3) {
                value = value.substring(0, 3) + '-' + value.substring(3);
            }
            this.value = value;
        });
    });
});

// Utility functions
function showToast(message, type = 'info') {
    var toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        toastContainer = document.createElement('div');
        toastContainer.id = 'toast-container';
        toastContainer.className = 'position-fixed top-0 end-0 p-3';
        toastContainer.style.zIndex = '1050';
        document.body.appendChild(toastContainer);
    }
    
    var toast = document.createElement('div');
    toast.className = 'toast align-items-center text-white bg-' + type + ' border-0';
    toast.setAttribute('role', 'alert');
    toast.innerHTML = '<div class="d-flex"><div class="toast-body">' + message + '</div>' +
                     '<button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>';
    
    toastContainer.appendChild(toast);
    
    if (typeof bootstrap !== 'undefined') {
        var bsToast = new bootstrap.Toast(toast);
        bsToast.show();
        
        toast.addEventListener('hidden.bs.toast', function() {
            toast.remove();
        });
    }
}

function formatCurrency(amount) {
    return 'CFA ' + parseFloat(amount).toFixed(0);
}

function validateEmail(email) {
    var re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

function validatePhone(phone) {
    var re = /^\d{3}-\d{3}-\d{4}$/;
    return re.test(phone);
}
