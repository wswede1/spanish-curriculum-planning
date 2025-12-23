/**
 * Duolingo-style gamification features for interactive lessons
 */

class LessonGamification {
    constructor(options = {}) {
        this.studentId = options.studentId || 'guest';
        this.lessonNumber = options.lessonNumber || 'unknown';
        this.totalQuestions = options.totalQuestions || 0;

        // Load saved state from localStorage
        this.state = this.loadState();

        // Initialize UI elements
        this.initUI();

        // Bind event listeners
        this.setupEventListeners();

        // Update initial display
        this.updateAllDisplays();
    }

    loadState() {
        const saved = localStorage.getItem(`gamification_${this.studentId}`);
        const defaults = {
            xp: 0,
            level: 1,
            streak: 0,
            lastActive: null,
            hearts: 5,
            maxHearts: 5,
            badges: [],
            lessonsCompleted: [],
            questionsAnswered: 0,
            questionsCorrect: 0,
            currentSessionXP: 0,
            currentSessionCorrect: 0,
            currentSessionTotal: 0
        };

        if (saved) {
            const state = JSON.parse(saved);
            // Check streak
            if (state.lastActive) {
                const lastDate = new Date(state.lastActive);
                const today = new Date();
                const diffDays = Math.floor((today - lastDate) / (1000 * 60 * 60 * 24));

                if (diffDays === 1) {
                    // Consecutive day - streak continues
                    state.streak = state.streak;
                } else if (diffDays > 1) {
                    // Missed a day - reset streak
                    state.streak = 0;
                } else if (diffDays === 0) {
                    // Same day - increment only once
                    state.streak = state.streak;
                }
            }

            return { ...defaults, ...state };
        }

        return defaults;
    }

    saveState() {
        this.state.lastActive = new Date().toISOString();
        localStorage.setItem(`gamification_${this.studentId}`, JSON.stringify(this.state));
    }

    initUI() {
        // Create gamification header
        const header = document.createElement('div');
        header.id = 'gamification-header';
        header.className = 'gamification-header';
        header.innerHTML = `
            <div class="gamification-stats">
                <div class="stat-item">
                    <div class="stat-icon">🔥</div>
                    <div class="stat-content">
                        <div class="stat-label">Racha</div>
                        <div class="stat-value" id="streak-value">${this.state.streak}</div>
                    </div>
                </div>

                <div class="stat-item">
                    <div class="stat-icon">⭐</div>
                    <div class="stat-content">
                        <div class="stat-label">XP</div>
                        <div class="stat-value" id="xp-value">${this.state.xp}</div>
                    </div>
                </div>

                <div class="stat-item">
                    <div class="stat-icon">📊</div>
                    <div class="stat-content">
                        <div class="stat-label">Nivel</div>
                        <div class="stat-value" id="level-value">${this.state.level}</div>
                    </div>
                </div>

                <div class="stat-item hearts-container">
                    <div class="hearts" id="hearts-display"></div>
                </div>
            </div>

            <div class="progress-container">
                <div class="progress-label">
                    <span>Progreso de la lección</span>
                    <span id="progress-text">0/${this.totalQuestions}</span>
                </div>
                <div class="progress-bar-container">
                    <div class="progress-bar" id="lesson-progress" style="width: 0%"></div>
                </div>
            </div>
        `;

        // Insert at top of main content
        const main = document.querySelector('main') || document.body;
        main.insertBefore(header, main.firstChild);

        // Create celebration overlay
        const overlay = document.createElement('div');
        overlay.id = 'celebration-overlay';
        overlay.className = 'celebration-overlay hidden';
        overlay.innerHTML = `
            <div class="celebration-content">
                <div class="celebration-icon">🎉</div>
                <div class="celebration-message">¡Excelente!</div>
                <div class="celebration-xp">+<span id="celebration-xp-value">0</span> XP</div>
            </div>
        `;
        document.body.appendChild(overlay);

        // Create confetti canvas
        const canvas = document.createElement('canvas');
        canvas.id = 'confetti-canvas';
        canvas.className = 'confetti-canvas hidden';
        document.body.appendChild(canvas);

        this.confettiCanvas = canvas;
        this.confettiContext = canvas.getContext('2d');

        // Update hearts display
        this.updateHeartsDisplay();
    }

    setupEventListeners() {
        // Listen for correct/incorrect answers from the main lesson script
        window.addEventListener('answerSubmitted', (e) => {
            this.handleAnswer(e.detail);
        });

        // Listen for lesson completion
        window.addEventListener('lessonCompleted', () => {
            this.handleLessonComplete();
        });
    }

    handleAnswer(detail) {
        const { isCorrect, questionId, xpEarned = 10 } = detail;

        this.state.currentSessionTotal++;
        this.state.questionsAnswered++;

        if (isCorrect) {
            this.state.currentSessionCorrect++;
            this.state.questionsCorrect++;

            // Award XP
            this.addXP(xpEarned);

            // Show celebration
            this.showCelebration(xpEarned);

            // Play success sound (if enabled)
            this.playSound('success');

        } else {
            // Lose a heart
            this.loseHeart();

            // Play error sound (if enabled)
            this.playSound('error');

            // Show encouraging message
            this.showEncouragement();
        }

        // Update progress
        this.updateProgress();
        this.saveState();
    }

    addXP(amount) {
        this.state.xp += amount;
        this.state.currentSessionXP += amount;

        // Check for level up
        const xpForNextLevel = this.state.level * 100;
        if (this.state.xp >= xpForNextLevel) {
            this.levelUp();
        }

        this.updateXPDisplay();
    }

    levelUp() {
        this.state.level++;
        this.state.xp = 0; // Reset XP for new level

        // Show level up animation
        this.showLevelUp();

        // Award a heart back
        this.state.hearts = Math.min(this.state.hearts + 1, this.state.maxHearts);
        this.updateHeartsDisplay();

        // Play level up sound
        this.playSound('levelup');
    }

    loseHeart() {
        if (this.state.hearts > 0) {
            this.state.hearts--;
            this.updateHeartsDisplay();

            // Shake hearts animation
            const heartsContainer = document.querySelector('.hearts-container');
            heartsContainer.classList.add('shake');
            setTimeout(() => heartsContainer.classList.remove('shake'), 500);

            // Check if out of hearts
            if (this.state.hearts === 0) {
                this.handleOutOfHearts();
            }
        }
    }

    handleOutOfHearts() {
        // Show game over overlay
        const overlay = document.createElement('div');
        overlay.className = 'hearts-depleted-overlay';
        overlay.innerHTML = `
            <div class="hearts-depleted-content">
                <div class="hearts-depleted-icon">💔</div>
                <h2>¡Te quedaste sin corazones!</h2>
                <p>Espera 5 minutos o revisa tus respuestas</p>
                <button onclick="window.gamification.refillHearts()" class="btn-primary">
                    Ver Anuncio para Recuperar ❤️
                </button>
                <button onclick="window.gamification.reviewMistakes()" class="btn-secondary">
                    Revisar Errores
                </button>
            </div>
        `;
        document.body.appendChild(overlay);

        // Disable all answer inputs
        this.disableAnswerInputs();

        // Start heart regeneration timer (5 minutes for 1 heart)
        this.startHeartRegeneration();
    }

    refillHearts() {
        this.state.hearts = this.state.maxHearts;
        this.updateHeartsDisplay();
        this.enableAnswerInputs();

        // Remove overlay
        const overlay = document.querySelector('.hearts-depleted-overlay');
        if (overlay) overlay.remove();

        this.saveState();
    }

    disableAnswerInputs() {
        document.querySelectorAll('input, textarea, button[type="submit"]').forEach(el => {
            el.disabled = true;
            el.classList.add('disabled-by-hearts');
        });
    }

    enableAnswerInputs() {
        document.querySelectorAll('.disabled-by-hearts').forEach(el => {
            el.disabled = false;
            el.classList.remove('disabled-by-hearts');
        });
    }

    startHeartRegeneration() {
        // Regenerate 1 heart every 5 minutes
        this.heartRegenInterval = setInterval(() => {
            if (this.state.hearts < this.state.maxHearts) {
                this.state.hearts++;
                this.updateHeartsDisplay();
                this.saveState();

                if (this.state.hearts === 1) {
                    // Re-enable inputs when first heart is back
                    this.enableAnswerInputs();
                    const overlay = document.querySelector('.hearts-depleted-overlay');
                    if (overlay) overlay.remove();
                }
            }

            if (this.state.hearts === this.state.maxHearts) {
                clearInterval(this.heartRegenInterval);
            }
        }, 5 * 60 * 1000); // 5 minutes
    }

    updateHeartsDisplay() {
        const heartsDisplay = document.getElementById('hearts-display');
        if (!heartsDisplay) return;

        heartsDisplay.innerHTML = '';
        for (let i = 0; i < this.state.maxHearts; i++) {
            const heart = document.createElement('span');
            heart.className = 'heart';
            heart.textContent = i < this.state.hearts ? '❤️' : '🤍';
            heartsDisplay.appendChild(heart);
        }
    }

    updateXPDisplay() {
        const xpValue = document.getElementById('xp-value');
        if (xpValue) {
            xpValue.textContent = this.state.xp;
            xpValue.classList.add('pulse');
            setTimeout(() => xpValue.classList.remove('pulse'), 300);
        }

        const levelValue = document.getElementById('level-value');
        if (levelValue) {
            levelValue.textContent = this.state.level;
        }
    }

    updateProgress() {
        const progressBar = document.getElementById('lesson-progress');
        const progressText = document.getElementById('progress-text');

        const percentage = (this.state.currentSessionTotal / this.totalQuestions) * 100;

        if (progressBar) {
            progressBar.style.width = `${percentage}%`;
        }

        if (progressText) {
            progressText.textContent = `${this.state.currentSessionTotal}/${this.totalQuestions}`;
        }
    }

    updateAllDisplays() {
        this.updateHeartsDisplay();
        this.updateXPDisplay();
        this.updateProgress();

        const streakValue = document.getElementById('streak-value');
        if (streakValue) {
            streakValue.textContent = this.state.streak;
        }
    }

    showCelebration(xp) {
        const overlay = document.getElementById('celebration-overlay');
        const xpValue = document.getElementById('celebration-xp-value');

        if (overlay && xpValue) {
            xpValue.textContent = xp;
            overlay.classList.remove('hidden');

            // Show confetti
            this.showConfetti();

            setTimeout(() => {
                overlay.classList.add('hidden');
            }, 1500);
        }
    }

    showLevelUp() {
        const overlay = document.getElementById('celebration-overlay');
        const message = overlay.querySelector('.celebration-message');
        const icon = overlay.querySelector('.celebration-icon');

        if (overlay) {
            icon.textContent = '🎊';
            message.textContent = `¡Nivel ${this.state.level}!`;
            overlay.classList.remove('hidden');

            // Big confetti
            this.showConfetti(100);

            setTimeout(() => {
                overlay.classList.add('hidden');
                icon.textContent = '🎉';
                message.textContent = '¡Excelente!';
            }, 3000);
        }
    }

    showEncouragement() {
        const messages = [
            '¡Casi! Inténtalo de nuevo',
            '¡No te rindas!',
            '¡Sigue intentando!',
            'Aprende de este error',
            '¡La práctica hace al maestro!'
        ];

        const message = messages[Math.floor(Math.random() * messages.length)];

        // Create temporary encouragement message
        const div = document.createElement('div');
        div.className = 'encouragement-message';
        div.textContent = message;
        document.body.appendChild(div);

        setTimeout(() => div.remove(), 2000);
    }

    showConfetti(particleCount = 50) {
        const canvas = this.confettiCanvas;
        const ctx = this.confettiContext;

        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        canvas.classList.remove('hidden');

        const particles = [];
        const colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#f7dc6f', '#b19cd9'];

        for (let i = 0; i < particleCount; i++) {
            particles.push({
                x: Math.random() * canvas.width,
                y: -20,
                width: Math.random() * 10 + 5,
                height: Math.random() * 10 + 5,
                color: colors[Math.floor(Math.random() * colors.length)],
                speedY: Math.random() * 3 + 2,
                speedX: Math.random() * 4 - 2,
                rotation: Math.random() * 360
            });
        }

        const animate = () => {
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            particles.forEach((p, index) => {
                ctx.save();
                ctx.translate(p.x, p.y);
                ctx.rotate(p.rotation * Math.PI / 180);
                ctx.fillStyle = p.color;
                ctx.fillRect(-p.width / 2, -p.height / 2, p.width, p.height);
                ctx.restore();

                p.y += p.speedY;
                p.x += p.speedX;
                p.rotation += 5;

                if (p.y > canvas.height) {
                    particles.splice(index, 1);
                }
            });

            if (particles.length > 0) {
                requestAnimationFrame(animate);
            } else {
                canvas.classList.add('hidden');
            }
        };

        animate();
    }

    playSound(type) {
        // Optional: implement sound effects
        // You can use Web Audio API or preloaded audio files
        if (!this.soundEnabled) return;

        const sounds = {
            success: 'success.mp3',
            error: 'error.mp3',
            levelup: 'levelup.mp3'
        };

        // Placeholder for actual implementation
        // const audio = new Audio(`/sounds/${sounds[type]}`);
        // audio.play().catch(() => {}); // Ignore errors if autoplay is blocked
    }

    handleLessonComplete() {
        // Increment streak
        this.state.streak++;

        // Add lesson to completed list
        if (!this.state.lessonsCompleted.includes(this.lessonNumber)) {
            this.state.lessonsCompleted.push(this.lessonNumber);
        }

        // Show completion screen
        this.showCompletionScreen();

        this.saveState();
    }

    showCompletionScreen() {
        const accuracy = (this.state.currentSessionCorrect / this.state.currentSessionTotal * 100).toFixed(0);

        const overlay = document.createElement('div');
        overlay.className = 'completion-overlay';
        overlay.innerHTML = `
            <div class="completion-content">
                <div class="completion-icon">🏆</div>
                <h2>¡Lección Completada!</h2>

                <div class="completion-stats">
                    <div class="completion-stat">
                        <div class="stat-number">${this.state.currentSessionXP}</div>
                        <div class="stat-label">XP Ganado</div>
                    </div>

                    <div class="completion-stat">
                        <div class="stat-number">${accuracy}%</div>
                        <div class="stat-label">Precisión</div>
                    </div>

                    <div class="completion-stat">
                        <div class="stat-number">${this.state.streak}</div>
                        <div class="stat-label">Racha</div>
                    </div>
                </div>

                <div class="completion-actions">
                    <button onclick="window.location.reload()" class="btn-primary">
                        Practicar Otra Vez
                    </button>
                    <button onclick="window.gamification.closeCompletion()" class="btn-secondary">
                        Continuar
                    </button>
                </div>
            </div>
        `;

        document.body.appendChild(overlay);

        // Big celebration
        this.showConfetti(150);
    }

    closeCompletion() {
        const overlay = document.querySelector('.completion-overlay');
        if (overlay) overlay.remove();
    }

    reviewMistakes() {
        // Scroll to first incorrect answer
        const incorrectAnswers = document.querySelectorAll('.answer-incorrect');
        if (incorrectAnswers.length > 0) {
            incorrectAnswers[0].scrollIntoView({ behavior: 'smooth', block: 'center' });
        }

        // Remove overlay
        const overlay = document.querySelector('.hearts-depleted-overlay');
        if (overlay) overlay.remove();
    }
}

// Export for use in templates
if (typeof module !== 'undefined' && module.exports) {
    module.exports = LessonGamification;
}
