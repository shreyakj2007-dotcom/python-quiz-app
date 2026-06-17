// Application State
let state = {
    playerName: "Anonymous",
    difficulty: "easy",
    timerSetting: "none",
    questionCount: 10,
    questions: [],
    currentQuestionIndex: 0,
    correctCount: 0,
    timer: null,
    timeLeft: 0
};

let currentUser = null;

// Anti-Cheat State
let stream = null;
let warningCount = 0;
let proctorInterval = null;

// DOM Elements
const screens = {
    login: document.getElementById("login-screen"),
    welcome: document.getElementById("welcome-screen"),
    quiz: document.getElementById("quiz-screen"),
    results: document.getElementById("results-screen"),
    leaderboard: document.getElementById("leaderboard-screen")
};

// Initialization
document.addEventListener("DOMContentLoaded", async () => {
    // Setup listeners for settings
    setupButtonGroup("difficulty-group", (val) => state.difficulty = val);
    setupButtonGroup("timer-group", (val) => state.timerSetting = val);
    
    document.getElementById("start-btn").addEventListener("click", startQuiz);
    document.getElementById("next-btn").addEventListener("click", nextQuestion);
    document.getElementById("restart-btn").addEventListener("click", showWelcomeScreen);
    document.getElementById("leaderboard-btn").addEventListener("click", showLeaderboard);
    document.getElementById("view-leaderboard-btn-results").addEventListener("click", showLeaderboard);
    document.getElementById("back-home-btn").addEventListener("click", showWelcomeScreen);

    // Check if the user is logged in
    await checkAuth();
});

async function checkAuth() {
    try {
        const response = await fetch('/api/user');
        if (response.ok) {
            const data = await response.json();
            if (data.logged_in) {
                currentUser = data;
                document.getElementById("player-name").value = currentUser.name;
                switchScreen("welcome");
                return;
            }
        }
        // If not logged in or error, show login screen
        switchScreen("login");
    } catch (err) {
        console.error("Auth check failed:", err);
        switchScreen("login");
    }
}

// Helper: Setup Button Groups
function setupButtonGroup(groupId, callback) {
    const container = document.getElementById(groupId);
    const buttons = container.querySelectorAll(".btn-outline");
    
    buttons.forEach(btn => {
        btn.addEventListener("click", () => {
            buttons.forEach(b => b.classList.remove("active"));
            btn.classList.add("active");
            callback(btn.dataset.value);
        });
    });
}

// Navigation
function switchScreen(screenName) {
    Object.values(screens).forEach(screen => {
        if(screen) screen.classList.remove("active");
    });
    if(screens[screenName]) screens[screenName].classList.add("active");
}

function showToast(message) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.classList.remove("hidden");
    toast.classList.add("show");
    
    setTimeout(() => {
        toast.classList.remove("show");
        setTimeout(() => toast.classList.add("hidden"), 300);
    }, 3000);
}

// Flow: Welcome
function showWelcomeScreen() {
    stopCamera(); 
    switchScreen("welcome");
}

// Flow: Quiz
async function startQuiz() {
    // Get name directly from the read-only input
    state.playerName = document.getElementById("player-name").value || "Anonymous";

    const countInput = parseInt(document.getElementById("question-count").value);
    state.questionCount = isNaN(countInput) ? 10 : countInput;

    const btn = document.getElementById("start-btn");
    btn.disabled = true;
    btn.innerHTML = "Loading... ⏳";

    // --- REQUEST CAMERA ACCESS ---
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
        document.getElementById("webcam").srcObject = stream;
        document.getElementById("anti-cheat-ui").classList.remove("hidden");
        warningCount = 0;
        document.getElementById("warning-count").textContent = warningCount;
        
        // --- START AI PROCTORING LOOP (Every 10 seconds) ---
        proctorInterval = setInterval(sendSnapshotToProctor, 10000);
        
    } catch (err) {
        alert("Camera access is required to take this quiz!");
        btn.disabled = false;
        btn.innerHTML = "Start Quiz 🚀";
        return; 
    }

    try {
        const response = await fetch(`/api/questions?difficulty=${state.difficulty}&count=${state.questionCount}`);
        const data = await response.json();
        
        if (data.error || !data.questions || data.questions.length === 0) {
            showToast("Error loading questions!");
            stopCamera();
            btn.disabled = false;
            btn.innerHTML = "Start Quiz 🚀";
            return;
        }

        state.questions = data.questions;
        state.currentQuestionIndex = 0;
        state.correctCount = 0;
        
        switchScreen("quiz");
        loadQuestion();
    } catch (err) {
        console.error(err);
        showToast("Network error. Please try again.");
        stopCamera();
    } finally {
        btn.disabled = false;
        btn.innerHTML = "Start Quiz 🚀";
    }
}

function loadQuestion() {
    document.getElementById("next-btn").classList.add("hidden");
    
    const question = state.questions[state.currentQuestionIndex];
    document.getElementById("question-text").textContent = question.question;
    
    // Update Meta info
    document.getElementById("question-counter").textContent = `Question ${state.currentQuestionIndex + 1} of ${state.questions.length}`;
    
    // Update Progress Bar
    const progress = ((state.currentQuestionIndex) / state.questions.length) * 100;
    document.getElementById("progress-bar").style.width = `${progress}%`;
    
    // Render Options
    const container = document.getElementById("options-container");
    container.innerHTML = "";
    
    Object.keys(question.options).sort().forEach(key => {
        const btn = document.createElement("button");
        btn.className = "option-btn";
        btn.dataset.key = key;
        btn.innerHTML = `<span>${key}. ${question.options[key]}</span>`;
        btn.addEventListener("click", () => selectOption(key));
        container.appendChild(btn);
    });

    // Handle Timer
    setupTimer();
}

function setupTimer() {
    clearInterval(state.timer);
    const timerDisplay = document.getElementById("timer-display");
    
    if (state.timerSetting === "none") {
        timerDisplay.classList.add("hidden");
        return;
    }

    state.timeLeft = parseInt(state.timerSetting);
    timerDisplay.classList.remove("hidden");
    const timeLeftSpan = document.getElementById("time-left");
    timeLeftSpan.textContent = state.timeLeft;

    state.timer = setInterval(() => {
        state.timeLeft--;
        timeLeftSpan.textContent = state.timeLeft;
        
        if (state.timeLeft <= 0) {
            clearInterval(state.timer);
            handleTimeOut();
        }
    }, 1000);
}

function selectOption(selectedKey) {
    clearInterval(state.timer); // Stop timer
    
    const question = state.questions[state.currentQuestionIndex];
    const correctKey = question.answer;
    
    const isCorrect = (selectedKey === correctKey);
    if (isCorrect) {
        state.correctCount++;
    }

    // Update UI for options
    const buttons = document.querySelectorAll(".option-btn");
    buttons.forEach(btn => {
        btn.disabled = true; // Disable all
        const key = btn.dataset.key;
        
        if (key === correctKey) {
            btn.classList.add("correct");
        } else if (key === selectedKey && !isCorrect) {
            btn.classList.add("wrong");
        }
    });

    document.getElementById("next-btn").classList.remove("hidden");
}

function handleTimeOut() {
    showToast("⏰ Time's up!");
    
    const question = state.questions[state.currentQuestionIndex];
    const correctKey = question.answer;

    const buttons = document.querySelectorAll(".option-btn");
    buttons.forEach(btn => {
        btn.disabled = true;
        if (btn.dataset.key === correctKey) {
            btn.classList.add("correct");
        }
    });

    document.getElementById("next-btn").classList.remove("hidden");
}

function nextQuestion() {
    state.currentQuestionIndex++;
    
    if (state.currentQuestionIndex < state.questions.length) {
        loadQuestion();
    } else {
        finishQuiz();
    }
}

// Flow: Results
async function finishQuiz() {
    clearInterval(state.timer);
    stopCamera(); 
    
    // Set 100% progress
    document.getElementById("progress-bar").style.width = "100%";
    
    try {
        const response = await fetch("/api/score", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                playerName: state.playerName,
                correctCount: state.correctCount,
                totalQuestions: state.questions.length,
                difficulty: state.difficulty
            })
        });
        
        const result = await response.json();
        
        document.getElementById("final-score").textContent = `${state.correctCount} / ${state.questions.length}`;
        document.getElementById("final-percentage").textContent = `${result.percentage.toFixed(1)}%`;
        document.getElementById("grade-badge").textContent = result.grade;
        document.getElementById("remark-text").textContent = result.remark;
        
        switchScreen("results");
    } catch (err) {
        console.error(err);
        showToast("Error saving score!");
    }
}

// Flow: Leaderboard
async function showLeaderboard() {
    switchScreen("leaderboard");
    const tbody = document.getElementById("leaderboard-body");
    tbody.innerHTML = "<tr><td colspan='4' class='text-center'>Loading...</td></tr>";
    
    try {
        const response = await fetch("/api/highscores");
        const data = await response.json();
        
        tbody.innerHTML = "";
        
        if (!data.highscores || data.highscores.length === 0) {
            tbody.innerHTML = "<tr><td colspan='4' class='text-center'>No high scores yet!</td></tr>";
            return;
        }

        data.highscores.forEach((entry, index) => {
            const tr = document.createElement("tr");
            
            let rankClass = "";
            if (index === 0) rankClass = "rank-1";
            else if (index === 1) rankClass = "rank-2";
            else if (index === 2) rankClass = "rank-3";

            tr.innerHTML = `
                <td class="${rankClass}">#${index + 1}</td>
                <td>${entry.player}</td>
                <td><span class="badge">${entry.difficulty}</span></td>
                <td><strong>${entry.score}</strong> (${entry.percentage})</td>
            `;
            tbody.appendChild(tr);
        });
    } catch (err) {
        console.error(err);
        tbody.innerHTML = "<tr><td colspan='4' class='text-center text-danger'>Error loading leaderboard.</td></tr>";
    }
}

// --- Anti-Cheat Handlers ---

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
        document.getElementById("anti-cheat-ui").classList.add("hidden");
    }
    if (proctorInterval) {
        clearInterval(proctorInterval);
    }
}

document.addEventListener("visibilitychange", () => {
    if (document.hidden && screens.quiz.classList.contains("active")) {
        triggerWarning("Tab switching detected! Do not leave the quiz.");
    }
});

window.addEventListener("blur", () => {
    if (screens.quiz.classList.contains("active")) {
        triggerWarning("You clicked outside the quiz window!");
    }
});

// Take a snapshot from the webcam and send it to Gemini Vision
async function sendSnapshotToProctor() {
    if (!stream || !screens.quiz.classList.contains("active")) return;
    
    const video = document.getElementById("webcam");
    const canvas = document.getElementById("snapshot-canvas");
    
    canvas.width = video.videoWidth || 320;
    canvas.height = video.videoHeight || 240;
    
    if (canvas.width === 0) return;
    
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    const imageData = canvas.toDataURL("image/jpeg", 0.5);
    
    try {
        const response = await fetch("/api/proctor", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ image: imageData })
        });
        const data = await response.json();
        
        if (data.violation) {
            triggerWarning(data.reason);
        }
    } catch (e) {
        console.error("Proctoring API error:", e);
    }
}

function triggerWarning(reason) {
    warningCount++;
    document.getElementById("warning-count").textContent = warningCount;
    showToast(`⚠️ WARNING: ${reason}`);
    
    if (warningCount >= 3) {
        showToast("❌ Quiz Terminated due to multiple violations.");
        finishQuiz(); 
    }
}