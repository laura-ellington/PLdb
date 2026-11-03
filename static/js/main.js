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

async function downloadGasUptake() {
    try {
        const filters = {
            pl_type: document.getElementById('pl-type').value,
            pl_class: document.getElementById('pl-class').value,
            porous: document.getElementById('porous').value,
            pc_type: document.getElementById('pc-type').value,
            has_gas_uptake: document.getElementById('has-gas-uptake').value
        };
        
        Object.keys(filters).forEach(key => {
            if (filters[key] === '') {
                delete filters[key];
            }
        });

        const queryParams = new URLSearchParams(filters);
        console.log('Fetching gas uptake data with params:', queryParams.toString());
        
        const response = await fetch(`/pls/export/gas-uptake?${queryParams}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'porous_liquids_gas_uptake.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        
        console.log('Gas uptake CSV downloaded successfully');
    } catch (error) {
        console.error('Error downloading gas uptake CSV:', error);
        alert('Error downloading gas uptake CSV: ' + error.message);
    }
}

async function downloadViscosity() {
    try {
        const filters = {
            pl_type: document.getElementById('pl-type').value,
            pl_class: document.getElementById('pl-class').value,
            porous: document.getElementById('porous').value,
            pc_type: document.getElementById('pc-type').value,
            has_gas_uptake: document.getElementById('has-gas-uptake').value
        };
        
        Object.keys(filters).forEach(key => {
            if (filters[key] === '') {
                delete filters[key];
            }
        });

        const queryParams = new URLSearchParams(filters);
        console.log('Fetching viscosity data with params:', queryParams.toString());
        
        const response = await fetch(`/pls/export/viscosity?${queryParams}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'porous_liquids_viscosity.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        
        console.log('Viscosity CSV downloaded successfully');
    } catch (error) {
        console.error('Error downloading viscosity CSV:', error);
        alert('Error downloading viscosity CSV: ' + error.message);
    }
}

async function downloadDensity() {
    try {
        const filters = {
            pl_type: document.getElementById('pl-type').value,
            pl_class: document.getElementById('pl-class').value,
            porous: document.getElementById('porous').value,
            pc_type: document.getElementById('pc-type').value,
            has_gas_uptake: document.getElementById('has-gas-uptake').value
        };
        
        Object.keys(filters).forEach(key => {
            if (filters[key] === '') {
                delete filters[key];
            }
        });

        const queryParams = new URLSearchParams(filters);
        console.log('Fetching density data with params:', queryParams.toString());
        
        const response = await fetch(`/pls/export/density?${queryParams}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'porous_liquids_density.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        
        console.log('Density CSV downloaded successfully');
    } catch (error) {
        console.error('Error downloading density CSV:', error);
        alert('Error downloading density CSV: ' + error.message);
    }
}

async function downloadStability() {
    try {
        const filters = {
            pl_type: document.getElementById('pl-type').value,
            pl_class: document.getElementById('pl-class').value,
            porous: document.getElementById('porous').value,
            pc_type: document.getElementById('pc-type').value,
            has_gas_uptake: document.getElementById('has-gas-uptake').value
        };
        
        Object.keys(filters).forEach(key => {
            if (filters[key] === '') {
                delete filters[key];
            }
        });

        const queryParams = new URLSearchParams(filters);
        console.log('Fetching stability data with params:', queryParams.toString());
        
        const response = await fetch(`/pls/export/stability?${queryParams}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'porous_liquids_stability.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        
        console.log('Stability CSV downloaded successfully');
    } catch (error) {
        console.error('Error downloading stability CSV:', error);
        alert('Error downloading stability CSV: ' + error.message);
    }
}

async function downloadThermalProperties() {
    try {
        const filters = {
            pl_type: document.getElementById('pl-type').value,
            pl_class: document.getElementById('pl-class').value,
            porous: document.getElementById('porous').value,
            pc_type: document.getElementById('pc-type').value,
            has_gas_uptake: document.getElementById('has-gas-uptake').value
        };
        
        Object.keys(filters).forEach(key => {
            if (filters[key] === '') {
                delete filters[key];
            }
        });

        const queryParams = new URLSearchParams(filters);
        console.log('Fetching thermal properties data with params:', queryParams.toString());
        
        const response = await fetch(`/pls/export/thermal-properties?${queryParams}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'porous_liquids_thermal_properties.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        
        console.log('Thermal properties CSV downloaded successfully');
    } catch (error) {
        console.error('Error downloading thermal properties CSV:', error);
        alert('Error downloading thermal properties CSV: ' + error.message);
    }
}

async function downloadGasRetention() {
    try {
        const filters = {
            pl_type: document.getElementById('pl-type').value,
            pl_class: document.getElementById('pl-class').value,
            porous: document.getElementById('porous').value,
            pc_type: document.getElementById('pc-type').value,
            has_gas_uptake: document.getElementById('has-gas-uptake').value
        };
        
        Object.keys(filters).forEach(key => {
            if (filters[key] === '') {
                delete filters[key];
            }
        });

        const queryParams = new URLSearchParams(filters);
        console.log('Fetching gas retention data with params:', queryParams.toString());
        
        const response = await fetch(`/pls/export/gas-retention?${queryParams}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'porous_liquids_gas_retention.csv';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
        
        console.log('Gas retention CSV downloaded successfully');
    } catch (error) {
        console.error('Error downloading gas retention CSV:', error);
        alert('Error downloading gas retention CSV: ' + error.message);
    }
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
                <td>${item.dois?.map(doi => `<a href="https://doi.org/${doi}" target="_blank" rel="noopener">${doi}</a>`).join('<br>') || 'N/A'}</td>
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
    console.log('DOM loaded, setting up event listeners...');
    
    // Debug: Check if all buttons exist
    const buttonIds = [
        'download-pl-data', 'download-references', 'download-pc-data',
        'download-gas-uptake', 'download-viscosity', 'download-density',
        'download-stability', 'download-thermal-properties', 'download-gas-retention'
    ];
    
    console.log('=== Button Debug Info ===');
    buttonIds.forEach(id => {
        const button = document.getElementById(id);
        console.log(`Button ${id}:`, button ? '✓ Found' : '✗ Not found');
        if (button) {
            console.log(`  - Text: "${button.textContent}"`);
            console.log(`  - Parent: ${button.parentElement?.className || 'unknown'}`);
        }
    });
    console.log('========================');
    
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
    
    // Add event listeners for download buttons with error checking
    const addDownloadListener = (buttonId, downloadFunction, functionName) => {
        const button = document.getElementById(buttonId);
        if (button) {
            button.addEventListener('click', async () => {
                console.log(`${functionName} button clicked`);
                try {
                    await downloadFunction();
                } catch (error) {
                    console.error(`Error in ${functionName}:`, error);
                    alert(`Error downloading CSV: ${error.message}`);
                }
            });
            console.log(`Event listener added for ${buttonId}`);
        } else {
            console.error(`Button not found: ${buttonId}`);
        }
    };
    
    addDownloadListener('download-pl-data', downloadPLData, 'downloadPLData');
    addDownloadListener('download-references', downloadReferences, 'downloadReferences');
    addDownloadListener('download-pc-data', downloadPCData, 'downloadPCData');
    addDownloadListener('download-gas-uptake', downloadGasUptake, 'downloadGasUptake');
    addDownloadListener('download-viscosity', downloadViscosity, 'downloadViscosity');
    addDownloadListener('download-density', downloadDensity, 'downloadDensity');
    addDownloadListener('download-stability', downloadStability, 'downloadStability');
    addDownloadListener('download-thermal-properties', downloadThermalProperties, 'downloadThermalProperties');
    addDownloadListener('download-gas-retention', downloadGasRetention, 'downloadGasRetention');
    
    console.log('All event listeners set up successfully');
    
    // Test if the gas uptake button exists and can be clicked
    const testButton = document.getElementById('download-gas-uptake');
    if (testButton) {
        console.log('✓ Gas uptake button found for testing');
        testButton.addEventListener('click', () => {
            console.log('Gas uptake button click detected!');
        });
    } else {
        console.error('Gas uptake button NOT found for testing');
    }
});
