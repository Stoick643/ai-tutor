/**
 * Python AI Tutor v2 - Challenge Interaction System
 */

class ChallengeManager {
    constructor() {
        this.currentHints = {};  // Track hint state for each challenge
        this.challengeState = {}; // Track overall state for each challenge
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        document.addEventListener('DOMContentLoaded', () => {
            // Run Code buttons
            document.querySelectorAll('.run-code-btn').forEach(button => {
                button.addEventListener('click', (e) => this.handleRunCode(e));
            });

            // Hint buttons  
            document.querySelectorAll('.hint-btn').forEach(button => {
                button.addEventListener('click', (e) => this.handleGetHint(e));
            });

            // Reset buttons
            document.querySelectorAll('.reset-btn').forEach(button => {
                button.addEventListener('click', (e) => this.handleReset(e));
            });

            // Validate buttons
            document.querySelectorAll('.validate-btn').forEach(button => {
                button.addEventListener('click', (e) => this.handleValidate(e));
            });

            // Code input change detection
            document.querySelectorAll('.code-input').forEach(textarea => {
                textarea.addEventListener('input', (e) => this.handleCodeChange(e));
            });
        });
    }

    async handleRunCode(event) {
        const button = event.target.closest('.run-code-btn');
        const challengeId = button.dataset.challengeId;
        const challengeBox = document.querySelector(`[data-challenge-id="${challengeId}"]`);
        const codeInput = challengeBox.querySelector('.code-input');
        const code = codeInput.value.trim();

        if (!code) {
            this.showFeedback(challengeBox, 'Please write some code first!', 'is-warning');
            return;
        }

        // Show loading state
        this.setButtonLoading(button, true);

        try {
            // Run the code
            const result = await window.pythonRunner.runPython(code);
            
            // Show output
            this.showOutput(challengeBox, result);
            
            // Show validate button if code ran successfully
            if (result.success && result.hasOutput) {
                this.showValidateButton(challengeBox);
            }
            
            // Store result for validation
            this.challengeState[challengeId] = {
                ...this.challengeState[challengeId],
                lastResult: result,
                code: code
            };

        } catch (error) {
            this.showOutput(challengeBox, {
                success: false,
                error: error.toString(),
                output: ''
            });
        } finally {
            this.setButtonLoading(button, false);
        }
    }

    async handleGetHint(event) {
        const button = event.target.closest('.hint-btn');
        const challengeId = button.dataset.challengeId;
        let hintNumber = parseInt(button.dataset.hintNumber) || 0;
        
        // Show loading state
        this.setButtonLoading(button, true);

        try {
            const response = await fetch(`/api/challenges/${challengeId}/hint/${hintNumber}`, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json'
                }
            });

            const data = await response.json();

            if (response.ok) {
                const challengeBox = document.querySelector(`[data-challenge-id="${challengeId}"]`);
                this.showHint(challengeBox, data.hint, data.encouragement);
                
                // Update hint button for next hint
                const nextHintNumber = hintNumber + 1;
                if (nextHintNumber < data.total_hints) {
                    button.dataset.hintNumber = nextHintNumber;
                    const span = button.querySelector('span:not(.icon)');
                    if (span) span.textContent = `Next Hint (${nextHintNumber + 1}/${data.total_hints})`;
                } else {
                    button.disabled = true;
                    const span = button.querySelector('span:not(.icon)');
                    if (span) span.textContent = 'No More Hints';
                }

                // Track hint usage
                this.currentHints[challengeId] = nextHintNumber;

            } else {
                this.showError(data.error || 'Failed to get hint');
            }

        } catch (error) {
            this.showError('Network error while getting hint');
        } finally {
            this.setButtonLoading(button, false);
        }
    }

    handleReset(event) {
        const button = event.target.closest('.reset-btn');
        const challengeId = button.dataset.challengeId;
        const challengeBox = document.querySelector(`[data-challenge-id="${challengeId}"]`);
        
        // Reset code input
        const codeInput = challengeBox.querySelector('.code-input');
        const originalCode = codeInput.getAttribute('data-original-code') || '';
        codeInput.value = originalCode;

        // Hide output, feedback, and hints
        this.hideOutput(challengeBox);
        this.hideFeedback(challengeBox);
        this.hideHint(challengeBox);
        this.hideValidateButton(challengeBox);

        // Reset hint button
        const hintButton = challengeBox.querySelector('.hint-btn');
        if (hintButton) {
            hintButton.dataset.hintNumber = '0';
            hintButton.disabled = false;
            const span = hintButton.querySelector('span:not(.icon)');
            if (span) span.textContent = 'Get Hint';
        }

        // Reset state
        delete this.challengeState[challengeId];
        delete this.currentHints[challengeId];

        // Visual feedback
        codeInput.classList.add('success-pulse');
        setTimeout(() => codeInput.classList.remove('success-pulse'), 600);
    }

    async handleValidate(event) {
        const button = event.target.closest('.validate-btn');
        const challengeId = button.dataset.challengeId;
        const challengeBox = document.querySelector(`[data-challenge-id="${challengeId}"]`);
        
        const state = this.challengeState[challengeId];
        if (!state || !state.lastResult) {
            this.showFeedback(challengeBox, 'Please run your code first!', 'is-warning');
            return;
        }

        // Show loading state
        this.setButtonLoading(button, true);

        try {
            const response = await fetch('/api/challenges/validate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    challenge_id: challengeId,
                    code: state.code,
                    output: state.lastResult.output || ''
                })
            });

            const data = await response.json();

            if (response.ok) {
                if (data.correct) {
                    this.showFeedback(challengeBox, data.feedback, 'is-success');
                    this.celebrateSuccess(challengeBox);
                    
                    // Update progress (this could trigger UI updates)
                    this.updateProgressDisplay();
                } else {
                    this.showFeedback(challengeBox, data.feedback, 'is-danger');
                    this.shakeChallenge(challengeBox);
                }
            } else {
                this.showFeedback(challengeBox, data.error || 'Validation failed', 'is-danger');
            }

        } catch (error) {
            this.showFeedback(challengeBox, 'Network error during validation', 'is-danger');
        } finally {
            this.setButtonLoading(button, false);
        }
    }

    handleCodeChange(event) {
        const textarea = event.target;
        const challengeId = textarea.dataset.challengeId;
        const challengeBox = document.querySelector(`[data-challenge-id="${challengeId}"]`);
        
        // Hide validation results when code changes
        this.hideFeedback(challengeBox);
        this.hideValidateButton(challengeBox);
    }

    showOutput(challengeBox, result) {
        const outputContainer = challengeBox.querySelector('.output-container');
        const outputContent = challengeBox.querySelector('.output-content');
        
        if (result.success) {
            outputContent.textContent = result.output || '(no output)';
            outputContent.className = 'output-content box has-background-black has-text-white';
        } else {
            outputContent.textContent = result.error || 'Unknown error';
            outputContent.className = 'output-content box has-background-danger has-text-white';
        }
        
        outputContainer.style.display = 'block';
        outputContainer.classList.add('fade-in');
    }

    hideOutput(challengeBox) {
        const outputContainer = challengeBox.querySelector('.output-container');
        outputContainer.style.display = 'none';
    }

    showFeedback(challengeBox, message, type = 'is-info') {
        const feedbackContainer = challengeBox.querySelector('.feedback-container');
        const feedbackMessage = challengeBox.querySelector('.feedback-message');
        
        feedbackMessage.textContent = message;
        feedbackMessage.className = `notification feedback-message ${type}`;
        
        feedbackContainer.style.display = 'block';
        feedbackContainer.classList.add('fade-in');
    }

    hideFeedback(challengeBox) {
        const feedbackContainer = challengeBox.querySelector('.feedback-container');
        feedbackContainer.style.display = 'none';
    }

    showHint(challengeBox, hint, encouragement = '') {
        const hintContainer = challengeBox.querySelector('.hint-container');
        const hintContent = challengeBox.querySelector('.hint-content');
        
        let content = hint;
        if (encouragement) {
            content = `<div style="margin-bottom: 0.5rem;"><em>${encouragement}</em></div>${hint}`;
        }
        
        hintContent.innerHTML = content;
        hintContainer.style.display = 'block';
        hintContainer.classList.add('fade-in');
    }

    hideHint(challengeBox) {
        const hintContainer = challengeBox.querySelector('.hint-container');
        hintContainer.style.display = 'none';
    }

    showValidateButton(challengeBox) {
        const validateButton = challengeBox.querySelector('.validate-btn');
        validateButton.style.display = 'inline-flex';
        validateButton.classList.add('fade-in');
    }

    hideValidateButton(challengeBox) {
        const validateButton = challengeBox.querySelector('.validate-btn');
        validateButton.style.display = 'none';
    }

    setButtonLoading(button, isLoading) {
        if (isLoading) {
            button.classList.add('is-loading');
            button.disabled = true;
        } else {
            button.classList.remove('is-loading');
            button.disabled = false;
        }
    }

    celebrateSuccess(challengeBox) {
        // Add success animation
        challengeBox.classList.add('success-pulse');
        setTimeout(() => challengeBox.classList.remove('success-pulse'), 600);
        
        // Confetti effect (simple version)
        this.showConfetti();
    }

    shakeChallenge(challengeBox) {
        challengeBox.classList.add('error-shake');
        setTimeout(() => challengeBox.classList.remove('error-shake'), 500);
    }

    showConfetti() {
        // Simple confetti effect
        const colors = ['#f43f5e', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b'];
        
        for (let i = 0; i < 50; i++) {
            setTimeout(() => {
                const confetti = document.createElement('div');
                confetti.style.cssText = `
                    position: fixed;
                    top: -10px;
                    left: ${Math.random() * 100}%;
                    width: 10px;
                    height: 10px;
                    background: ${colors[Math.floor(Math.random() * colors.length)]};
                    z-index: 10000;
                    animation: confetti-fall 3s linear forwards;
                    transform: rotate(${Math.random() * 360}deg);
                `;
                
                document.body.appendChild(confetti);
                
                setTimeout(() => confetti.remove(), 3000);
            }, Math.random() * 300);
        }
        
        // Add confetti animation if not exists
        if (!document.getElementById('confetti-style')) {
            const style = document.createElement('style');
            style.id = 'confetti-style';
            style.textContent = `
                @keyframes confetti-fall {
                    to {
                        transform: translateY(100vh) rotate(720deg);
                        opacity: 0;
                    }
                }
            `;
            document.head.appendChild(style);
        }
    }

    async updateProgressDisplay() {
        try {
            const response = await fetch('/api/progress');
            const progressData = await response.json();
            
            // Update any progress indicators on the page
            // This would update progress bars, completion counts, etc.
            console.log('Progress updated:', progressData);
            
        } catch (error) {
            console.error('Failed to update progress:', error);
        }
    }

    showError(message) {
        const notification = document.createElement('div');
        notification.className = 'notification is-danger';
        notification.style.cssText = 'position: fixed; top: 20px; right: 20px; z-index: 10000; max-width: 400px;';
        notification.innerHTML = `
            <button class="delete"></button>
            ${message}
        `;
        
        document.body.appendChild(notification);
        
        // Add close functionality
        const deleteBtn = notification.querySelector('.delete');
        deleteBtn.addEventListener('click', () => {
            notification.remove();
        });
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.remove();
            }
        }, 5000);
    }
}

// Initialize challenge manager
window.challengeManager = new ChallengeManager();