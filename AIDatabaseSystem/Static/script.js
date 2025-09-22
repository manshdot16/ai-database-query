$(document).ready(function () {
    $('#executeQuery').click(function () {
        executeQuery();
    });

    $('#processExcel').click(function () {
        processExcel();
    });

    $('#queryInput').keypress(function (e) {
        if (e.which === 13 && !e.shiftKey) {
            e.preventDefault();
            executeQuery();
        }
    });

    loadRecentSearches();

    $('#loadingSpinner').hide();
});

function executeQuery() {
    const query = $('#queryInput').val().trim();
    if (!query) {
        alert('Please enter a query');
        return;
    }

    $('#loadingSpinner').show();
    $('#noResults').hide();

    $.ajax({
        url: '/api/query',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify({ query: query }),
        success: function (response) {
            $('#loadingSpinner').hide();
            if (response.error) {
                alert('Error: ' + response.error);
            } else {
                displayResults(response);
                loadRecentSearches(); 
            }
        },
        error: function (xhr) {
            $('#loadingSpinner').hide();
            alert('Error executing query: ' + xhr.responseText);
        }
    });
}

function processExcel() {
    const fileInput = document.getElementById('excelFile');
    if (!fileInput.files.length) {
        alert('Please select an Excel file');
        return;
    }

    const formData = new FormData();
    formData.append('file', fileInput.files[0]);

    $('#loadingSpinner').show();
    $('#noResults').hide();

    $.ajax({
        url: '/api/upload-template',
        type: 'POST',
        data: formData,
        processData: false,
        contentType: false,
        success: function (response) {
            $('#loadingSpinner').hide();
            if (response.error) {
                alert('Error: ' + response.error);
            } else {
                displayResults(response);
                loadRecentSearches(); 
            }
        },
        error: function (xhr) {
            $('#loadingSpinner').hide();
            alert('Error processing Excel file: ' + xhr.responseText);
        }
    });
}

function displayResults(result) {
    const container = $('#resultsContainer');
    container.empty();

    if (result.error) {
        container.html('<div class="alert alert-danger">Error: ' + result.error + '</div>');
        return;
    }

    if (!result.data || result.data.length === 0) {
        container.html('<div class="alert alert-info">No results found</div>');
        return;
    }

    let table = '<div class="table-responsive"><table class="table table-striped table-bordered"><thead><tr>';

    result.columns.forEach(col => {
        table += '<th>' + col + '</th>';
    });
    table += '</tr></thead><tbody>';

    result.data.forEach(row => {
        table += '<tr>';
        row.forEach(cell => {
            table += '<td>' + (cell !== null ? cell : 'NULL') + '</td>';
        });
        table += '</tr>';
    });

    table += '</tbody></table></div>';

    table += '<button class="btn btn-success mt-3" onclick="exportToExcel()"><i class="fas fa-file-excel me-2"></i>Export to Excel</button>';

    container.html(table);

    window.currentResult = result;
}

function exportToExcel() {
    if (!window.currentResult) {
        alert('No data to export');
        return;
    }

    $('#loadingSpinner').show();

    $.ajax({
        url: '/api/export-excel',
        type: 'POST',
        contentType: 'application/json',
        data: JSON.stringify({
            columns: window.currentResult.columns,
            data: window.currentResult.data
        }),
        xhrFields: {
            responseType: 'blob'
        },
        success: function (blob) {
            $('#loadingSpinner').hide();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'query_results.xlsx';
            document.body.appendChild(a);
            a.click();
            a.remove();
            window.URL.revokeObjectURL(url);
        },
        error: function (xhr) {
            $('#loadingSpinner').hide();
            alert('Error exporting to Excel: ' + xhr.responseText);
        }
    });
}

function loadRecentSearches() {
    $.ajax({
        url: '/api/recent-searches',
        type: 'GET',
        success: function (searches) {
            const container = $('#recentSearches');
            container.empty();

            if (searches.length === 0) {
                container.html('<p class="text-muted">No recent searches</p>');
                return;
            }

            searches.forEach(search => {
                const searchItem = $('<div class="recent-search"></div>');
                searchItem.html(`
                    <strong>${search.query}</strong>
                    <small class="text-muted d-block">${new Date(search.timestamp).toLocaleString()}</small>
                    <small class="text-muted">${search.result_count} results</small>
                `);
                searchItem.click(function () {
                    $('#queryInput').val(search.query);
                    $('#query-tab').click();
                });
                container.append(searchItem);
            });
        },
        error: function (xhr) {
            $('#recentSearches').html('<p class="text-muted">Error loading recent searches</p>');
        }
    });
}