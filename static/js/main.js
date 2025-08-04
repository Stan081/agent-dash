document.addEventListener('DOMContentLoaded', () => {
    const appContainer = document.getElementById('app-container');
    // --- Global State ---
    let appState = {
        // isLoggedIn is now determined by whether projectConfig is set
        projectConfig: null,
        cardQueries: {},
    };

    // --- State Management with Backend ---
    const loadState = async () => {
        try {
            const response = await fetch('/api/state');
            if (!response.ok) throw new Error('Failed to load state from server.');
            const state = await response.json();
            appState = state;
        } catch (error) {
            console.error('Error loading state:', error);
            // Use default state if loading fails
            appState = { projectConfig: null, cardQueries: {} };
        }
    };

    const saveState = async () => {
        try {
            await fetch('/api/state', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(appState),
            });
        } catch (error) {
            console.error('Error saving state:', error);
        }
    };

    // --- Router ---
    const router = () => {
        const mainContent = document.getElementById('main-content');
        if (!mainContent) return;

        mainContent.innerHTML = ''; // Clear previous content

        // New Router Logic:
        // 1. No projectConfig -> Show Login
        // 2. projectConfig exists but no projectName -> Show Setup
        // 3. projectConfig with projectName exists -> Show Dashboard
        if (!appState.projectConfig) {
            const page = document.getElementById('login-page-template').content.cloneNode(true);
            mainContent.appendChild(page);
            initLoginPage();
        } else if (!appState.projectConfig.projectName) {
            const page = document.getElementById('setup-page-template').content.cloneNode(true);
            mainContent.appendChild(page);
            initSetupPage();
        } else {
            const page = document.getElementById('dashboard-page-template').content.cloneNode(true);
            mainContent.appendChild(page);
            initDashboardPage();
        }
        // Show navbar if a project config exists (i.e., user is past the login screen)
        document.querySelector('.navbar').classList.toggle('hidden', !appState.projectConfig);
    };

    // --- Page Initializers ---
    const initLoginPage = () => {
        const loginForm = document.getElementById('login-form');
        const loginError = document.getElementById('login-error');
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            
            if (username === 'admin' && password === 'password') {
                // Set an empty project config to signify login is complete
                appState.projectConfig = {}; 
                await saveState(); // Persist this intermediate state
                router(); // Re-route to show the setup page
            } else {
                loginError.textContent = 'Invalid username or password.';
                loginError.classList.remove('hidden');
            }
        });
    };

    const initSetupPage = () => {
        const setupForm = document.getElementById('setup-form');
        // The event listener must be async to use 'await'
        setupForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const projectName = document.getElementById('project-name').value.trim();
            const mongodbUri = document.getElementById('mongodb-uri').value.trim();
            if (projectName && mongodbUri) {
                appState.projectConfig = { projectName, mongodbUri };
                await saveState(); // Persist the full project config
                router(); // Re-route to the dashboard
            }
        });
    };

    const initDashboardPage = () => {
        const cardContainer = document.getElementById('card-container');
        const addCardBtn = document.getElementById('add-card-btn');
        let cardIdCounter = 0;

        const createNewCard = () => {
            const cardId = `card-${cardIdCounter++}`;
            const cardTemplate = document.getElementById('card-template').content.cloneNode(true);
            const cardElement = cardTemplate.querySelector('.card');
            cardElement.id = cardId;
            cardContainer.appendChild(cardTemplate);

            const queryInput = cardElement.querySelector('.query-input');
            const submitBtn = cardElement.querySelector('.submit-btn');
            const editBtn = cardElement.querySelector('.edit-btn');
            const deleteBtn = cardElement.querySelector('.delete-btn');
            const resultsOutput = cardElement.querySelector('.results-output');

            queryInput.value = appState.cardQueries[cardId] || '';

            deleteBtn.addEventListener('click', () => {
                delete appState.cardQueries[cardId];
                cardElement.remove();
            });

            editBtn.addEventListener('click', () => {
                queryInput.classList.remove('hidden');
                submitBtn.classList.remove('hidden');
                editBtn.classList.add('hidden');
                queryInput.focus();
            });

            submitBtn.addEventListener('click', async () => {
                const message = queryInput.value.trim();
                if (!message) return;
                
                appState.cardQueries[cardId] = message;
                await saveState(); // Persist query change
                resultsOutput.innerHTML = '<div class="loading-spinner"></div>';

                try {
                    const response = await fetch('/query', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            message: message,
                            database: appState.projectConfig.projectName, // Using project name as DB name
                            collection: 'users', // Hardcoded for now
                            models: {}
                        }),
                    });
                    if (!response.ok) throw new Error((await response.json()).detail || 'Request failed');
                    const data = await response.json();
                    resultsOutput.innerHTML = data.html;

                    // Initialize DataTables on the new results table
                    const resultsTable = resultsOutput.querySelector('.results-table');
                    if (resultsTable) {
                        $(resultsTable).DataTable({
                            "pageLength": 5, // Show 5 rows per page by default
                            "lengthChange": false, // Hide the 'show X entries' dropdown
                            "searching": false, // Hide the search box for a cleaner look
                        });
                    }
                    queryInput.classList.add('hidden');
                    submitBtn.classList.add('hidden');
                    editBtn.classList.remove('hidden');
                } catch (error) {
                    resultsOutput.innerHTML = `<p style="color: var(--danger-color);">Error: ${error.message}</p>`;
                }
            });
        };

        addCardBtn.addEventListener('click', createNewCard);
        if (cardContainer.children.length === 0) createNewCard();
    };

    // --- Main App Initialization ---
    const initApp = async () => {
        await loadState(); // Load persistent state from server first
        
        const appTemplate = document.getElementById('app-template').content.cloneNode(true);
        appContainer.appendChild(appTemplate);

        const logoutBtn = document.getElementById('logout-btn');
        logoutBtn.addEventListener('click', async () => {
            // To log out, we clear the project config and save the empty state
            appState.projectConfig = null;
            appState.cardQueries = {}; // Also clear cards on logout
            await saveState();
            window.location.reload(); // Easiest way to reset the app state fully
        });

        router();
    };

    initApp();
});
