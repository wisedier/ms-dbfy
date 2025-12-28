// Search functionality
document.addEventListener('DOMContentLoaded', function() {
    const searchForm = document.getElementById('searchForm');
    const contentSearch = document.getElementById('contentSearch');
    const pathSearch = document.getElementById('pathSearch');
    const contextLengthInput = document.getElementById('contextLength');
    const fontSizeInput = document.getElementById('fontSize');
    const clearBtn = document.getElementById('clearBtn');
    const resultsContainer = document.getElementById('resultsContainer');
    const resultsBody = document.getElementById('resultsBody');
    const resultCount = document.getElementById('resultCount');
    const emptyState = document.getElementById('emptyState');

    // Store all documents in memory
    let allDocuments = [];

    // Handle form submission (search button click)
    searchForm.addEventListener('submit', function(e) {
        e.preventDefault();
        performSearch();
    });

    // Handle clear button
    clearBtn.addEventListener('click', function() {
        contentSearch.value = '';
        pathSearch.value = '';
        performSearch();
    });

    function performSearch() {
        const content = contentSearch.value.trim();
        const path = pathSearch.value.trim();

        // Show/hide content column based on whether we're searching by content
        const contentHeader = document.getElementById('contentHeader');
        if (content) {
            contentHeader.style.display = '';
        } else {
            contentHeader.style.display = 'none';
        }

        // Filter documents client-side
        const filtered = filterDocuments(allDocuments, content, path);

        // Display results
        displayResults(filtered, content);
    }

    function filterDocuments(documents, content, path) {
        if (!documents || documents.length === 0) {
            return [];
        }

        // Pre-compute lowercase search terms for better performance
        const contentSearchLower = content ? content.toLowerCase() : null;
        const pathSearchLower = path ? path.toLowerCase() : null;

        // Use for loop instead of filter for better performance with large datasets
        const filtered = [];
        for (let i = 0; i < documents.length; i++) {
            const doc = documents[i];
            
            // Filter by content
            if (contentSearchLower) {
                const contentLower = (doc.content || '').toLowerCase();
                if (!contentLower.includes(contentSearchLower)) {
                    continue;
                }
            }

            // Filter by path
            if (pathSearchLower) {
                const pathLower = (doc.file_path || '').toLowerCase();
                if (!pathLower.includes(pathSearchLower)) {
                    continue;
                }
            }

            filtered.push(doc);
        }

        return filtered;
    }

    function displayResults(documents, searchContent) {
        if (documents.length === 0) {
            resultsContainer.style.display = 'none';
            emptyState.style.display = 'block';
            return;
        }

        resultsContainer.style.display = 'block';
        emptyState.style.display = 'none';
        resultCount.textContent = documents.length;

        // Get context length and font size from user input
        const contextLength = parseInt(contextLengthInput.value) || 100;
        const fontSize = parseInt(fontSizeInput.value) || 14;

        // Apply font size to results table
        resultsBody.style.fontSize = fontSize + 'px';

        // Use DocumentFragment for better performance
        const fragment = document.createDocumentFragment();

        // Pre-compile regex for highlighting if searching by content
        const highlightRegex = searchContent ? new RegExp(`(${escapeRegex(searchContent)})`, 'gi') : null;

        // Create table rows in batch - display all results
        for (let i = 0; i < documents.length; i++) {
            const doc = documents[i];
            const row = document.createElement('tr');
            row.className = 'hover:bg-gray-50 transition-colors';

            // Format date
            const updatedDate = doc.updated_at 
                ? new Date(doc.updated_at).toLocaleDateString('en-US', { 
                    year: 'numeric', 
                    month: 'short', 
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                  })
                : '';

            // Build row HTML with inline font size to override Tailwind classes
            let rowHtml = `
                <td class="px-4 py-3 font-medium text-gray-900" style="font-size: ${fontSize}px;">${escapeHtml(doc.file_name || '')}</td>
                <td class="px-4 py-3 text-gray-600 font-mono" style="font-size: ${fontSize}px;">${escapeHtml(doc.file_path || '')}</td>
            `;

            // Add content snippet if searching by content
            if (searchContent && doc.content) {
                const contentSnippet = extractContentSnippet(doc.content, searchContent, highlightRegex, contextLength);
                rowHtml += `<td class="px-4 py-3 text-gray-600 break-words" style="font-size: ${fontSize}px;">${contentSnippet}</td>`;
            }

            rowHtml += `<td class="px-4 py-3 text-gray-500" style="font-size: ${fontSize}px;">${updatedDate}</td>`;

            row.innerHTML = rowHtml;
            fragment.appendChild(row);
        }

        // Clear and update DOM in one operation
        resultsBody.innerHTML = '';
        resultsBody.appendChild(fragment);
    }

    function extractContentSnippet(content, searchTerm, highlightRegex, contextLength) {
        if (!content || !searchTerm) {
            return '';
        }

        // Use provided context length or default to 100
        const context = contextLength || 100;

        // Case-insensitive search - find all occurrences
        const searchLower = searchTerm.toLowerCase();
        const contentLower = content.toLowerCase();
        const occurrences = [];
        let index = contentLower.indexOf(searchLower);
        
        // Find all occurrences (no limit)
        while (index !== -1) {
            occurrences.push(index);
            index = contentLower.indexOf(searchLower, index + 1);
        }

        if (occurrences.length === 0) {
            // Keyword not found, return first 200 chars
            return escapeHtml(content.length > 200 ? content.substring(0, 200) + '...' : content);
        }

        // Extract context around each occurrence
        const snippets = [];
        
        for (let i = 0; i < occurrences.length; i++) {
            const occurrenceIndex = occurrences[i];
            const start = Math.max(0, occurrenceIndex - context);
            const end = Math.min(content.length, occurrenceIndex + searchTerm.length + context);
            
            let snippet = content.substring(start, end);
            
            // Add ellipsis if not at start/end
            if (start > 0) {
                snippet = '...' + snippet;
            }
            if (end < content.length) {
                snippet = snippet + '...';
            }

            // Highlight the search term in this snippet (use pre-compiled regex if provided)
            const regex = highlightRegex || new RegExp(`(${escapeRegex(searchTerm)})`, 'gi');
            snippet = escapeHtml(snippet).replace(regex, '<mark class="bg-yellow-200">$1</mark>');
            
            snippets.push(snippet);
        }

        // Combine all snippets with separators
        return snippets.join('<br><br>');
    }

    function escapeRegex(text) {
        return text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // Load all documents on page load
    function loadAllDocuments() {
        // Show loading state
        const contentHeader = document.getElementById('contentHeader');
        contentHeader.style.display = 'none';
        // Set initial font size
        const fontSize = parseInt(fontSizeInput.value) || 14;
        resultsBody.style.fontSize = fontSize + 'px';
        resultsBody.innerHTML = '<tr><td colspan="3" class="px-4 py-8 text-center text-gray-500">Loading documents...</td></tr>';
        resultsContainer.style.display = 'block';
        emptyState.style.display = 'none';

        // Fetch all documents
        fetch('/api/documents')
            .then(response => response.json())
            .then(data => {
                allDocuments = data.data || [];
                // Display all documents initially
                performSearch();
            })
            .catch(error => {
                console.error('Error loading documents:', error);
                resultsBody.innerHTML = '<tr><td colspan="3" class="px-4 py-8 text-center text-red-500">Error loading documents. Please refresh the page.</td></tr>';
            });
    }

    // Initialize: load all documents
    loadAllDocuments();
});


