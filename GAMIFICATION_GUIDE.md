# 🎮 Gamification Integration Guide

## Overview

This guide shows how to add Duolingo-style gamification features to your interactive Spanish lessons.

## ✨ Features Included

### 1. **XP System** ⭐
- Earn points for correct answers
- Different XP values for different question types
- Visual XP gain animations

### 2. **Level System** 📊
- Progress through levels based on XP
- Level up celebrations with confetti
- Earn bonus hearts on level up

### 3. **Hearts/Lives System** ❤️
- Start with 5 hearts
- Lose 1 heart for incorrect answers
- Hearts regenerate over time (1 per 5 minutes)
- Game pauses when out of hearts

### 4. **Streak Tracking** 🔥
- Daily streak counter
- Encourages consistent practice
- Automatically tracks last active date

### 5. **Progress Bar** 📈
- Real-time lesson completion tracking
- Visual progress feedback
- Question counter

### 6. **Celebration Animations** 🎉
- Confetti for correct answers
- Bouncing icons
- Smooth transitions
- Big celebration on level up

### 7. **Encouraging Feedback** 💬
- Positive messages for incorrect answers
- No harsh criticism
- Growth mindset language

### 8. **Completion Screen** 🏆
- End-of-lesson summary
- Accuracy percentage
- Total XP earned
- Option to retry or continue

---

## 📦 Files Created

1. **`gamification.js`** - Core gamification logic
2. **`gamification.css`** - All visual styles
3. **`gamification_integration_example.html`** - Working demo

---

## 🚀 Integration Steps

### Step 1: Add to Your Jinja2 Template

Update your `lesson_plan_interactive.html.j2` template:

```html
<head>
    <!-- Your existing styles -->
    <link rel="stylesheet" href="{{ url_for('static', filename='css/gamification.css') }}">
</head>

<body>
    <!-- Your lesson content -->

    <!-- Add before closing </body> -->
    <script src="{{ url_for('static', filename='js/gamification.js') }}"></script>
    <script>
        // Initialize gamification
        const totalQuestions = {{ total_questions }};
        window.gamification = new LessonGamification({
            studentId: '{{ student_id }}',
            lessonNumber: '{{ lesson.number }}',
            totalQuestions: totalQuestions
        });

        // Your existing answer submission code
        // Dispatch events for gamification integration
        window.dispatchEvent(new CustomEvent('answerSubmitted', {
            detail: {
                isCorrect: isCorrect,
                questionId: questionId,
                xpEarned: isCorrect ? 10 : 0  // Adjust XP values
            }
        }));
    </script>
</body>
```

### Step 2: Update Your YAML Files

Add XP values to questions:

```yaml
questions:
  multiple_choice:
    - question_id: "q1"
      question_text: "¿Dónde estás?"
      xp_value: 10  # Add this field
      options: [...]

  short_answer:
    - question_id: "q2"
      question_text: "Describe tu día"
      xp_value: 20  # Higher XP for written responses
      rubric: "..."
```

### Step 3: Modify Your Backend API

Update `api.py` to include XP in responses:

```python
@app.post("/api/submit-activity")
async def submit_activity(submission: ActivitySubmission):
    # Your existing code

    # Calculate XP
    xp_earned = 0
    if mc_results["all_correct"]:
        xp_earned += len(submission.mc_answers) * 10

    # Include in response
    return FeedbackResponse(
        mc_results=mc_results,
        ai_feedback=ai_feedback,
        submission_id=db_submission.id,
        completed=True,
        xp_earned=xp_earned  # Add this field
    )
```

### Step 4: Copy Files to Static Directory

```bash
# Copy CSS
cp src/curriculum/templates/gamification.css src/static/css/

# Copy JavaScript
cp src/curriculum/templates/gamification.js src/static/js/
```

---

## 🎨 Customization Options

### Adjust XP Values

In `gamification.js`, line 160:

```javascript
handleAnswer(detail) {
    const { isCorrect, questionId, xpEarned = 10 } = detail;

    // Change default XP here
    // Multiple choice: 10 XP
    // Short answer: 20 XP
    // Complex questions: 30 XP
}
```

### Change Heart Behavior

In `gamification.js`, line 33:

```javascript
hearts: 5,          // Starting hearts
maxHearts: 5,       // Maximum hearts
```

Line 309 for regeneration time:

```javascript
}, 5 * 60 * 1000);  // 5 minutes = 300,000ms
// Change to 2 * 60 * 1000 for 2 minutes
```

### Modify Celebration Messages

In `gamification.js`, line 357:

```javascript
const messages = [
    '¡Casi! Inténtalo de nuevo',
    '¡No te rindas!',
    // Add your own messages here
];
```

### Customize Colors

In `gamification.css`, line 9:

```css
.gamification-header {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    /* Change gradient colors */
}
```

---

## 🎯 Advanced Features

### Add Sound Effects

1. Create a `sounds/` directory with audio files:
   - `success.mp3`
   - `error.mp3`
   - `levelup.mp3`

2. Enable sound in `gamification.js`:

```javascript
constructor(options = {}) {
    // ...
    this.soundEnabled = true;  // Enable sound
}
```

### Implement Badges System

Add to `gamification.js`:

```javascript
checkBadges() {
    const badges = [
        {
            id: 'first_lesson',
            name: 'Primer Paso',
            icon: '🎓',
            condition: () => this.state.lessonsCompleted.length >= 1
        },
        {
            id: 'streak_3',
            name: 'En Racha',
            icon: '🔥',
            condition: () => this.state.streak >= 3
        },
        {
            id: 'level_5',
            name: 'Ascenso',
            icon: '⭐',
            condition: () => this.state.level >= 5
        }
    ];

    badges.forEach(badge => {
        if (badge.condition() && !this.state.badges.includes(badge.id)) {
            this.awardBadge(badge);
        }
    });
}

awardBadge(badge) {
    this.state.badges.push(badge.id);
    this.showBadgeNotification(badge);
    this.saveState();
}
```

### Add Leaderboard

Create a new backend endpoint:

```python
@app.get("/api/leaderboard")
async def get_leaderboard(class_id: str):
    # Query top students by XP
    top_students = db.query(StudentProgress)\
        .filter_by(class_id=class_id)\
        .order_by(StudentProgress.total_xp.desc())\
        .limit(10)\
        .all()

    return {"leaderboard": top_students}
```

Display in frontend:

```javascript
async function showLeaderboard() {
    const response = await fetch('/api/leaderboard?class_id=sp1_period2');
    const data = await response.json();

    // Display leaderboard UI
}
```

---

## 📊 Tracking Student Progress

### Store in Database

Extend your `StudentSubmission` model:

```python
class StudentProgress(Base):
    __tablename__ = "student_progress"

    id = Column(Integer, primary_key=True)
    student_id = Column(String, index=True)
    total_xp = Column(Integer, default=0)
    level = Column(Integer, default=1)
    streak = Column(Integer, default=0)
    hearts = Column(Integer, default=5)
    last_active = Column(DateTime)
    badges = Column(JSON, default=[])
```

### Sync with Backend

In your frontend, periodically sync state:

```javascript
async function syncProgress() {
    await fetch('/api/sync-progress', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(window.gamification.state)
    });
}

// Sync every 2 minutes
setInterval(syncProgress, 2 * 60 * 1000);
```

---

## 🎓 Best Practices

### 1. **Balance Difficulty**
- Easy questions: 5-10 XP
- Medium questions: 10-20 XP
- Hard questions: 20-30 XP
- Written responses: 20-40 XP

### 2. **Heart Management**
- Don't make hearts too punishing
- Allow review of mistakes without losing hearts
- Consider giving hints before heart loss

### 3. **Celebration Timing**
- Keep animations short (< 2 seconds)
- Don't interrupt student flow
- Big celebrations only for major achievements

### 4. **Accessibility**
- Provide option to disable animations
- Don't rely only on color for feedback
- Include text alternatives for icons

### 5. **Mobile Optimization**
- Test on small screens
- Reduce animation complexity on mobile
- Ensure touch targets are large enough

---

## 🐛 Troubleshooting

### Issue: Gamification header not showing

**Solution:** Check that JavaScript is loaded after DOM:

```javascript
document.addEventListener('DOMContentLoaded', () => {
    window.gamification = new LessonGamification({...});
});
```

### Issue: Progress not saving

**Solution:** Check localStorage permissions and quotas:

```javascript
try {
    localStorage.setItem('test', 'test');
    localStorage.removeItem('test');
} catch (e) {
    console.error('localStorage not available:', e);
}
```

### Issue: Animations laggy

**Solution:** Use CSS transforms instead of absolute positioning:

```css
/* Good */
.celebration-content {
    transform: scale(1);
}

/* Avoid */
.celebration-content {
    width: 500px;
    height: 300px;
}
```

---

## 🎉 Demo Features to Try

Open `gamification_integration_example.html` to test:

1. **Answer correctly** → See XP gain, confetti, progress bar update
2. **Answer incorrectly** → Lose heart, see encouragement message
3. **Complete lesson** → See completion screen with stats
4. **Lose all hearts** → See game-over screen with regeneration info
5. **Check localStorage** → See persistent state between sessions

---

## 📈 Future Enhancements

### Planned Features:
- [ ] Daily challenges with bonus XP
- [ ] Friend system and multiplayer modes
- [ ] Customizable avatars
- [ ] More badge types
- [ ] Power-ups (hints, heart refills)
- [ ] Time-based challenges
- [ ] Achievement showcase page
- [ ] Social sharing of progress

---

## 🤝 Contributing

To add new gamification features:

1. Update `gamification.js` with new methods
2. Add corresponding CSS in `gamification.css`
3. Update this guide
4. Test across browsers
5. Consider mobile experience

---

## 📞 Support

For questions or issues:
- Check the demo file for working examples
- Review browser console for errors
- Ensure all files are properly linked
- Test in private/incognito mode to rule out caching

---

**Happy Gamifying! 🎮🎉**
