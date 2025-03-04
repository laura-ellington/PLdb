let plChart = null;

async function fetchData(filters = {}) {
    try {
        const queryParams = new URLSearchParams(filters);
        const response = await fetch(`/pls/filtered?${queryParams}`);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        console.log('Fetched data:', data); // Debug log
        return data;
    } catch (error) {
        console.error('Error fetching data:', error);
        return { pls: [] };
    }
}

async function downloadPLData() {
    // Get current filter values
    const filters = {
        pl_type: document.getElementById('pl-type').value,
        pl_class: document.getElementById('pl-class').value,
        porous: document.getElementById('porous').value,
        pc_type: document.getElementById('pc-type').value,
        has_gas_uptake: document.getElementById('has-gas-uptake').value
    };
    
    // Remove empty filters
    Object.keys(filters).forEach(key => {
        if (filters[key] === '') {
            delete filters[key];
        }
    });

    // Add filters to export URL
    const queryParams = new URLSearchParams(filters);
    const response = await fetch(`/pls/export?${queryParams}`);
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'porous_liquids_data.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

async function downloadReferences() {
    // Get current filter values
    const filters = {
        pl_type: document.getElementById('pl-type').value,
        pl_class: document.getElementById('pl-class').value,
        porous: document.getElementById('porous').value,
        pc_type: document.getElementById('pc-type').value,
        has_gas_uptake: document.getElementById('has-gas-uptake').value
    };
    
    // Remove empty filters
    Object.keys(filters).forEach(key => {
        if (filters[key] === '') {
            delete filters[key];
        }
    });

    // Add filters to export URL
    const queryParams = new URLSearchParams(filters);
    const response = await fetch(`/pls/export/references?${queryParams}`);
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'porous_liquids_references.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

async function downloadPCData() {
    // Get current filter values
    const filters = {
        pl_type: document.getElementById('pl-type').value,
        pl_class: document.getElementById('pl-class').value,
        porous: document.getElementById('porous').value,
        pc_type: document.getElementById('pc-type').value,
        has_gas_uptake: document.getElementById('has-gas-uptake').value
    };
    
    // Remove empty filters
    Object.keys(filters).forEach(key => {
        if (filters[key] === '') {
            delete filters[key];
        }
    });

    // Add filters to export URL
    const queryParams = new URLSearchParams(filters);
    const response = await fetch(`/pls/export/pc-data?${queryParams}`);
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'porous_components_data.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

function updateTable(data) {
    const tbody = document.querySelector('#pl-table tbody');
    tbody.innerHTML = '';
    
    if (!data.pls || !Array.isArray(data.pls)) {
        console.error('Invalid data format:', data);
        return;
    }
    
    data.pls.forEach(item => {
        try {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${item.pl?.pl_id || 'N/A'}</td>
                <td>${item.pc?.porous_component_name || 'N/A'}</td>
                <td>${item.solvent?.name || 'N/A'}</td>
                <td>${item.pl?.porous?.toString() || 'N/A'}</td>
                <td>${item.pl_class?.porous_liquid_class_name || 'N/A'}</td>
            `;
            tbody.appendChild(row);
        } catch (error) {
            console.error('Error creating row:', error, item);
        }
    });
}

function updateChart(data) {
    const ctx = document.getElementById('plChart').getContext('2d');
    
    if (plChart) {
        plChart.destroy();
    }
    
    // Example visualization: count of porous vs non-porous
    const porousCount = data.pls.filter(item => item.pl.porous).length;
    const nonPorousCount = data.pls.filter(item => !item.pl.porous).length;
    
    plChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Porous', 'Non-Porous'],
            datasets: [{
                label: 'Distribution of Porous Liquids',
                data: [porousCount, nonPorousCount],
                backgroundColor: ['#3498db', '#e74c3c']
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Event Listeners
document.addEventListener('DOMContentLoaded', async () => {
    const data = await fetchData();
    updateTable(data);
    updateChart(data);
    
    document.getElementById('filter-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const filters = {
            pl_type: document.getElementById('pl-type').value,
            pl_class: document.getElementById('pl-class').value,
            porous: document.getElementById('porous').value,
            pc_type: document.getElementById('pc-type').value,
            has_gas_uptake: document.getElementById('has-gas-uptake').value
        };
        
        // Remove empty filters
        Object.keys(filters).forEach(key => {
            if (filters[key] === '') {
                delete filters[key];
            }
        });
        
        const data = await fetchData(filters);
        updateTable(data);
        updateChart(data);
    });
    
    document.getElementById('download-pl-data').addEventListener('click', downloadPLData);
    document.getElementById('download-references').addEventListener('click', downloadReferences);
    document.getElementById('download-pc-data').addEventListener('click', downloadPCData);
});
