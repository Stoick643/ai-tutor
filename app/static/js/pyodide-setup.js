/**
 * Python AI Tutor v2 - Pyodide Setup and Python Execution
 */

class PythonRunner {
    constructor() {
        this.pyodide = null;
        this.isLoading = false;
        this.isReady = false;
        this.initializePyodide();
    }

    async initializePyodide() {
        if (this.isLoading || this.isReady) return;
        
        // Check if Pyodide is already loaded globally
        if (window.pyodide && typeof window.pyodide.runPython === 'function') {
            console.log("Pyodide already loaded globally");
            this.pyodide = window.pyodide;
            this.isReady = true;
            this.enableRunButtons();
            return;
        }
        
        // Check if Pyodide was loaded in this browser session
        const pyodideLoaded = sessionStorage.getItem('pyodide_loaded');
        const showLoadingUI = pyodideLoaded !== 'true';
        
        if (pyodideLoaded === 'true') {
            console.log("Pyodide was loaded in this session, reloading silently...");
        }
        
        this.isLoading = true;
        console.log(showLoadingUI ? "Loading Pyodide for first time..." : "Reloading Pyodide silently...");
        
        try {
            // Show loading indicator only on first load
            if (showLoadingUI) {
                this.showGlobalLoading("Loading Python environment...");
            }
            
            // Load Pyodide
            this.pyodide = await loadPyodide({
                indexURL: "https://cdn.jsdelivr.net/pyodide/v0.24.1/full/"
            });
            
            // Store globally for reuse across page navigation
            window.pyodide = this.pyodide;
            
            // Mark as loaded in session storage
            sessionStorage.setItem('pyodide_loaded', 'true');
            
            console.log("Pyodide loaded successfully");
            this.isReady = true;
            this.isLoading = false;
            
            // Hide loading indicator only if it was shown
            if (showLoadingUI) {
                this.hideGlobalLoading();
            }
            
            // Enable all run buttons
            this.enableRunButtons();
            
        } catch (error) {
            console.error("Failed to load Pyodide:", error);
            this.isLoading = false;
            this.showError("Failed to load Python environment. Please refresh the page.");
        }
    }

    async runPython(code) {
        if (!this.isReady) {
            if (!this.isLoading) {
                await this.initializePyodide();
            }
            return { success: false, error: "Python environment is still loading..." };
        }

        try {
            // Clear previous output
            this.pyodide.runPython(`
import sys
from io import StringIO
sys.stdout = StringIO()
sys.stderr = StringIO()
            `);

            // Run the user's code
            this.pyodide.runPython(code);

            // Capture output
            const stdout = this.pyodide.runPython("sys.stdout.getvalue()");
            const stderr = this.pyodide.runPython("sys.stderr.getvalue()");

            return {
                success: true,
                output: stdout || '',
                error: stderr || '',
                hasOutput: stdout.length > 0 || stderr.length > 0
            };

        } catch (error) {
            return {
                success: false,
                error: error.toString(),
                output: '',
                hasOutput: true
            };
        }
    }

    showGlobalLoading(message = "Loading...") {
        // Create or update global loading overlay
        let overlay = document.getElementById('python-loading-overlay');
        if (!overlay) {
            overlay = document.createElement('div');
            overlay.id = 'python-loading-overlay';
            overlay.style.cssText = `
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.8);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 9999;
                color: white;
                font-size: 1.2rem;
            `;
            document.body.appendChild(overlay);
        }
        
        overlay.innerHTML = `
            <div style="text-align: center;">
                <div class="loader" style="border: 4px solid #f3f3f3; border-top: 4px solid #3498db; border-radius: 50%; width: 50px; height: 50px; animation: spin 2s linear infinite; margin: 0 auto 20px;"></div>
                <div>${message}</div>
            </div>
        `;
        overlay.style.display = 'flex';
        
        // Add spinner animation if not already added
        if (!document.getElementById('spinner-style')) {
            const style = document.createElement('style');
            style.id = 'spinner-style';
            style.textContent = `
                @keyframes spin {
                    0% { transform: rotate(0deg); }
                    100% { transform: rotate(360deg); }
                }
            `;
            document.head.appendChild(style);
        }
    }

    hideGlobalLoading() {
        const overlay = document.getElementById('python-loading-overlay');
        if (overlay) {
            overlay.style.display = 'none';
        }
    }

    enableRunButtons() {
        const runButtons = document.querySelectorAll('.run-code-btn, .button[onclick*="runExample"]');
        runButtons.forEach(button => {
            button.disabled = false;
            button.classList.remove('is-loading');
            
            // Update button text if it was showing loading state
            const span = button.querySelector('span:not(.icon)');
            if (span && span.textContent.includes('Loading')) {
                span.textContent = 'Run Code';
            }
        });
    }

    showError(message) {
        // Show error notification
        const notification = document.createElement('div');
        notification.className = 'notification is-danger';
        notification.style.cssText = 'position: fixed; top: 20px; right: 20px; z-index: 10000; max-width: 400px;';
        notification.innerHTML = `
            <button class="delete"></button>
            <strong>Python Environment Error:</strong><br>
            ${message}
        `;
        
        document.body.appendChild(notification);
        
        // Add close functionality
        const deleteBtn = notification.querySelector('.delete');
        deleteBtn.addEventListener('click', () => {
            notification.remove();
        });
        
        // Auto-remove after 10 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 10000);
    }
}

// Global singleton instance - only create if doesn't exist
if (!window.pythonRunner) {
    window.pythonRunner = new PythonRunner();
}

// Global function for running examples
window.runExample = async function(code) {
    const result = await window.pythonRunner.runPython(code);
    
    // Find or create output area
    let outputArea = document.querySelector('.example-output');
    if (!outputArea) {
        outputArea = document.createElement('div');
        outputArea.className = 'example-output notification is-info';
        outputArea.style.marginTop = '1rem';
        
        // Insert after the example button
        const exampleSection = document.querySelector('.code-example-section');
        if (exampleSection) {
            exampleSection.appendChild(outputArea);
        }
    }
    
    if (result.success) {
        outputArea.className = 'example-output notification is-success';
        outputArea.innerHTML = `
            <strong>Output:</strong><br>
            <code style="background: none; color: inherit;">${result.output || '(no output)'}</code>
        `;
    } else {
        outputArea.className = 'example-output notification is-danger';
        outputArea.innerHTML = `
            <strong>Error:</strong><br>
            <code style="background: none; color: inherit;">${result.error}</code>
        `;
    }
    
    outputArea.style.display = 'block';
};