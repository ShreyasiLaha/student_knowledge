# Student Knowledge-Based Expert System
### An Intelligent Rule-Based Academic Analysis System

A college-level Artificial Intelligence project demonstrating classical expert system architecture, first-order predicate logic, production rules, and forward-chaining deduction.

---

## 🌟 Key Highlights

- **Pure Symbolic AI Architecture**: Built with a dedicated Python forward-chaining inference engine; operates without black-box machine learning models or external paid APIs.
- **Strict Determinism**: Evaluates academic conditions against 8 formal IF–THEN production rules with exact thresholds.
- **First-Order Predicate Logic**: Formulates working memory facts such as `HighAttendance(s)`, `LowMarks(s)`, and `AssignmentsDone(s)`.
- **Transparent Explanation Facility**: Step-by-step auditability showing matched conditions, fired rules, priority resolution, and actionable recommendations.
- **Pre-Configured Demonstration Records**: One-click benchmark profiles (Riya, Arjun, Meera, Kabir) for immediate testing and verification.

---

## 📁 Project Structure

```
student_knowledge/
├── app.py                 # Flask web application routes & API endpoints
├── expert_engine.py       # Knowledge Base, Predicates & Forward Chaining Engine
├── templates/
│   ├── base.html          # Global layout template with header & footer
│   ├── index.html         # Landing page: intro, how it works, features & AI concepts
│   ├── dashboard.html     # Student input form, sample buttons & results visualization
│   └── knowledge.html     # Dedicated knowledge base & architecture documentation
├── static/
│   ├── css/
│   │   └── style.css      # Academic Navy/Lavender theme & responsive layout
│   └── js/
│       └── script.js      # Form handler, AJAX inference & dynamic rendering
├── test_engine.py         # Unit tests for rule engine, predicates & priorities
├── test_app.py            # Integration tests for routes, APIs & templates
└── README.md              # Project documentation
```

---

## 🚀 How to Run the Application

### 1. Requirements
- Python 3.8+ (tested with Python 3.12)
- Flask (`pip install Flask`)

### 2. Start the Server
Run the Flask application from the project root:
```bash
python app.py
```

### 3. Open in Browser
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

---

## 🧠 Knowledge Base: Exact Eight Rules

| Rule ID | IF Conditions (Antecedents) | THEN Conclusion (Consequent) | Prescribed Recommendation |
|:-------:|:---------------------------|:----------------------------|:--------------------------|
| **R1** | `LowAttendance` | **Attendance Shortage** | Attend more classes. Aim for at least 75% attendance. |
| **R2** | `HighAttendance` AND `HighMarks` AND `AssignmentsDone` | **Excellent Student** | Great work! Try advanced topics, projects or competitions. |
| **R3** | `LowMarks` AND `LowStudyHours` | **At Risk** | Increase daily study time and meet your teacher for guidance. |
| **R4** | `LowMarks` AND `HighStudyHours` | **Needs Better Study Method** | You study enough, so change HOW you study: practice problems and revise. |
| **R5** | `AverageMarks` AND `AssignmentsDone` | **Satisfactory Student** | Good progress. Revise regularly to move into the top group. |
| **R6** | `AssignmentsPending` | **Incomplete Assignments** | Submit your pending assignments as soon as possible. |
| **R7** | `HighMarks` AND `LowAttendance` | **Talented but Irregular** | You score well, but attend regularly to stay consistent. |
| **R8** | `AverageMarks` AND `LowAttendance` | **Needs Improvement** | Improve attendance first; marks will follow. |

---

## 📐 Predicate Generation Thresholds

The system converts raw student inputs into working memory facts using exact thresholds:

- **Attendance**:
  - `Attendance >= 75` &rarr; `HighAttendance(student)`
  - `Attendance < 75` &rarr; `LowAttendance(student)`
- **Average Marks**:
  - `Marks >= 75` &rarr; `HighMarks(student)`
  - `Marks >= 50 and < 75` &rarr; `AverageMarks(student)`
  - `Marks < 50` &rarr; `LowMarks(student)`
- **Study Hours**:
  - `Study Hours >= 3` &rarr; `HighStudyHours(student)`
  - `Study Hours < 3` &rarr; `LowStudyHours(student)`
- **Assignments**:
  - `Yes` &rarr; `AssignmentsDone(student)`
  - `No` &rarr; `AssignmentsPending(student)`

---

## 🏆 Conflict Resolution Priority Order

When multiple rules fire simultaneously, conflict resolution selects the primary **Overall Status** according to this exact descending priority:

1. **Excellent Student**
2. **At Risk**
3. **Needs Better Study Method**
4. **Talented but Irregular**
5. **Needs Improvement**
6. **Satisfactory Student**
7. **Attendance Shortage**
8. **Incomplete Assignments**

*(If no rules fire, the system displays "No specific status found".)*

---

## 🧪 Sample Demonstration Benchmark Profiles

| Sample | Name | Attendance | Marks | Study Hours | Assignments | Expected Overall Status | Rules Fired |
|:------:|:----:|:----------:|:-----:|:-----------:|:-----------:|:-----------------------:|:-----------:|
| **Sample 1** | Riya | 90% | 85% | 4 hrs | Yes | **Excellent Student** | R2 |
| **Sample 2** | Arjun | 40% | 35% | 1 hr | No | **At Risk** | R1, R3, R6 |
| **Sample 3** | Meera | 80% | 30% | 4 hrs | Yes | **Needs Better Study Method** | R4 |
| **Sample 4** | Kabir | 85% | 60% | 2 hrs | Yes | **Satisfactory Student** | R5 |

---

## 🔬 Running Test Suites

Execute all unit and integration tests using Python's standard `unittest` framework:
```bash
python -m unittest discover
```
All 16 test cases verify input validation bounds, predicate generation, rule firing, priority resolution, and API endpoints.

