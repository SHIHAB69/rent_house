// Main JavaScript file

// Auto-hide messages after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });

    // Load divisions for search modal
    loadDivisions();

    // Smooth dropdown menu handling
    initSmoothDropdown();
});

// Smooth dropdown menu with delay
function initSmoothDropdown() {
    const dropdowns = document.querySelectorAll('.nav-dropdown');
    
    dropdowns.forEach(dropdown => {
        let hideTimeout;
        const menu = dropdown.querySelector('.dropdown-menu');
        
        // Show dropdown on mouse enter
        dropdown.addEventListener('mouseenter', function() {
            clearTimeout(hideTimeout);
            dropdown.classList.add('dropdown-open');
        });
        
        // Hide dropdown on mouse leave with delay
        dropdown.addEventListener('mouseleave', function() {
            hideTimeout = setTimeout(() => {
                dropdown.classList.remove('dropdown-open');
            }, 150); // 150ms delay before hiding
        });
        
        // Keep dropdown open when hovering over menu
        if (menu) {
            menu.addEventListener('mouseenter', function() {
                clearTimeout(hideTimeout);
                dropdown.classList.add('dropdown-open');
            });
            
            menu.addEventListener('mouseleave', function() {
                hideTimeout = setTimeout(() => {
                    dropdown.classList.remove('dropdown-open');
                }, 150);
            });
        }
    });
}

// Search Modal Functions
function openSearchModal() {
    const modal = document.getElementById('searchModal');
    if (modal) {
        modal.style.display = 'flex';
        document.body.style.overflow = 'hidden';
    }
}

function closeSearchModal() {
    const modal = document.getElementById('searchModal');
    if (modal) {
        modal.style.display = 'none';
        document.body.style.overflow = '';
    }
}

// Close modal on ESC key
document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        closeSearchModal();
    }
});

// Category filter buttons
document.addEventListener('DOMContentLoaded', function() {
    const categoryButtons = document.querySelectorAll('.category-filter-btn');
    categoryButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Remove active class from all buttons
            categoryButtons.forEach(btn => btn.classList.remove('active'));
            // Add active class to clicked button
            this.classList.add('active');
            // Set hidden input value
            document.getElementById('selected-category').value = this.dataset.category;
        });
    });
    
    // Highlight active category in the category filter bar based on URL
    const categoryLinks = document.querySelectorAll('.category-filter-bar .category-btn');
    const urlParams = new URLSearchParams(window.location.search);
    const currentCategory = urlParams.get('category');
    
    if (currentCategory) {
        categoryLinks.forEach(link => {
            const href = link.getAttribute('href');
            if (href && href.includes(`category=${currentCategory}`)) {
                link.classList.add('active');
            }
        });
    }
});

// Load Divisions
function loadDivisions() {
    fetch('/api/locations/divisions/')
        .then(response => response.json())
        .then(data => {
            const divisionSelect = document.getElementById('modal-division');
            if (divisionSelect) {
                divisionSelect.innerHTML = '<option value="">Select division</option>';
                // Handle paginated response (results array) or direct array
                const divisions = data.results || data;
                divisions.forEach(division => {
                    const option = document.createElement('option');
                    option.value = division.id;
                    option.textContent = division.name;
                    divisionSelect.appendChild(option);
                });
            }
        })
        .catch(error => {
            console.error('Error loading divisions:', error);
        });
}

// Load Districts based on Division
function loadDistricts(divisionId) {
    const districtSelect = document.getElementById('modal-district');
    const areaSelect = document.getElementById('modal-area');
    
    if (!divisionId) {
        districtSelect.disabled = true;
        districtSelect.innerHTML = '<option value="">Select division first</option>';
        areaSelect.disabled = true;
        areaSelect.innerHTML = '<option value="">Select division first</option>';
        return;
    }
    
    fetch(`/api/locations/districts/?division=${divisionId}`)
        .then(response => response.json())
        .then(data => {
            districtSelect.disabled = false;
            districtSelect.innerHTML = '<option value="">Select district</option>';
            // Handle paginated response (results array) or direct array
            const districts = data.results || data;
            districts.forEach(district => {
                const option = document.createElement('option');
                option.value = district.id;
                option.textContent = district.name;
                districtSelect.appendChild(option);
            });
            
            // Reset area select
            areaSelect.disabled = true;
            areaSelect.innerHTML = '<option value="">Select district first</option>';
        })
        .catch(error => {
            console.error('Error loading districts:', error);
        });
}

// Load Areas based on District
function loadAreas(districtId) {
    const areaSelect = document.getElementById('modal-area');
    
    if (!districtId) {
        areaSelect.disabled = true;
        areaSelect.innerHTML = '<option value="">Select district first</option>';
        return;
    }
    
    fetch(`/api/locations/areas/?district=${districtId}`)
        .then(response => response.json())
        .then(data => {
            areaSelect.disabled = false;
            areaSelect.innerHTML = '<option value="">Select area</option>';
            // Handle paginated response (results array) or direct array
            const areas = data.results || data;
            areas.forEach(area => {
                const option = document.createElement('option');
                option.value = area.id;
                option.textContent = area.name;
                areaSelect.appendChild(option);
            });
        })
        .catch(error => {
            console.error('Error loading areas:', error);
        });
}

// Image preview functionality
function previewImage(input, previewId) {
    if (input.files && input.files[0]) {
        const reader = new FileReader();
        reader.onload = function(e) {
            document.getElementById(previewId).src = e.target.result;
            document.getElementById(previewId).style.display = 'block';
        };
        reader.readAsDataURL(input.files[0]);
    }
}

// Add loading state to forms
document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', function() {
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.textContent = 'Processing...';
        }
    });
});
