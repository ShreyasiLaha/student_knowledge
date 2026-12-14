"""
Student Knowledge-Based Expert System - Inference Engine
Implements knowledge base rules, predicate generation, forward chaining,
and prioritization according to the AI project specification.
"""

from typing import Dict, Any, List, Tuple


# Exact Eight Rules Definition
KNOWLEDGE_BASE = [
    {
        "id": "R1",
        "name": "Attendance Shortage Rule",
        "conditions": ["LowAttendance"],
        "conditions_text": "IF LowAttendance",
        "conclusion": "Attendance Shortage",
        "advice": "Attend more classes. Aim for at least 75% attendance."
    },
    {
        "id": "R2",
        "name": "Academic Excellence Rule",
        "conditions": ["HighAttendance", "HighMarks", "AssignmentsDone"],
        "conditions_text": "IF HighAttendance AND HighMarks AND AssignmentsDone",
        "conclusion": "Excellent Student",
        "advice": "Great work! Try advanced topics, projects or competitions."
    },
    {
        "id": "R3",
        "name": "Academic Risk Rule",
        "conditions": ["LowMarks", "LowStudyHours"],
        "conditions_text": "IF LowMarks AND LowStudyHours",
        "conclusion": "At Risk",
        "advice": "Increase daily study time and meet your teacher for guidance."
    },
    {
        "id": "R4",
        "name": "Study Methodology Rule",
        "conditions": ["LowMarks", "HighStudyHours"],
        "conditions_text": "IF LowMarks AND HighStudyHours",
        "conclusion": "Needs Better Study Method",
        "advice": "You study enough, so change HOW you study: practice problems and revise."
    },
    {
        "id": "R5",
        "name": "Satisfactory Progress Rule",
        "conditions": ["AverageMarks", "AssignmentsDone"],
        "conditions_text": "IF AverageMarks AND AssignmentsDone",
        "conclusion": "Satisfactory Student",
        "advice": "Good progress. Revise regularly to move into the top group."
    },
    {
        "id": "R6",
        "name": "Pending Assignments Rule",
        "conditions": ["AssignmentsPending"],
        "conditions_text": "IF AssignmentsPending",
        "conclusion": "Incomplete Assignments",
        "advice": "Submit your pending assignments as soon as possible."
    },
    {
        "id": "R7",
        "name": "Irregular High Performer Rule",
        "conditions": ["HighMarks", "LowAttendance"],
        "conditions_text": "IF HighMarks AND LowAttendance",
        "conclusion": "Talented but Irregular",
        "advice": "You score well, but attend regularly to stay consistent."
    },
    {
        "id": "R8",
        "name": "Attendance & Average Performance Rule",
        "conditions": ["AverageMarks", "LowAttendance"],
        "conditions_text": "IF AverageMarks AND LowAttendance",
        "conclusion": "Needs Improvement",
        "advice": "Improve attendance first; marks will follow."
    }
]

# Exact Status Priority Order
STATUS_PRIORITY = [
    "Excellent Student",
    "At Risk",
    "Needs Better Study Method",
    "Talented but Irregular",
    "Needs Improvement",
    "Satisfactory Student",
    "Attendance Shortage",
    "Incomplete Assignments"
]

# Sample Demonstration Records
SAMPLE_DATA = [
    {
        "id": "sample-1",
        "name": "Riya",
        "attendance": 90,
        "marks": 85,
        "study_hours": 4,
        "assignments": "Yes",
        "expected_status": "Excellent Student",
        "expected_rules": ["R2"],
        "description": "High attendance, top marks, sufficient study hours and all assignments completed."
    },
    {
        "id": "sample-2",
        "name": "Arjun",
        "attendance": 40,
        "marks": 35,
        "study_hours": 1,
        "assignments": "No",
        "expected_status": "At Risk",
        "expected_rules": ["R1", "R3", "R6"],
        "description": "Low attendance, failing marks, minimal study hours and pending assignments."
    },
    {
        "id": "sample-3",
        "name": "Meera",
        "attendance": 80,
        "marks": 30,
        "study_hours": 4,
        "assignments": "Yes",
        "expected_status": "Needs Better Study Method",
        "expected_rules": ["R4"],
        "description": "Good attendance and high study hours, but struggling with low marks."
    },
    {
        "id": "sample-4",
        "name": "Kabir",
        "attendance": 85,
        "marks": 60,
        "study_hours": 2,
        "assignments": "Yes",
        "expected_status": "Satisfactory Student",
        "expected_rules": ["R5"],
        "description": "Solid attendance, average marks and completed assignments."
    }
]


def validate_student_inputs(
    name: Any,
    attendance: Any,
    marks: Any,
    study_hours: Any,
    assignments: Any
) -> Tuple[bool, Dict[str, Any], str]:
    """
    Validates all student inputs against system rules.
    - Attendance must be between 0 and 100.
    - Marks must be between 0 and 100.
    - Study hours must be between 0 and 24.
    - Non-numeric or missing values are rejected.
    - Empty name defaults to "Student".
    - Assignments must be 'Yes' or 'No'.
    """
    # Name validation
    cleaned_name = str(name).strip() if name is not None else ""
    if not cleaned_name:
        cleaned_name = "Student"

    # Attendance validation
    if attendance is None or str(attendance).strip() == "":
        return False, {}, "Attendance Percentage is required."
    try:
        att_val = float(attendance)
    except (ValueError, TypeError):
        return False, {}, "Attendance must be a valid number between 0 and 100."
    if att_val < 0 or att_val > 100:
        return False, {}, f"Attendance must be between 0 and 100 (entered: {att_val})."

    # Marks validation
    if marks is None or str(marks).strip() == "":
        return False, {}, "Average Marks is required."
    try:
        marks_val = float(marks)
    except (ValueError, TypeError):
        return False, {}, "Average Marks must be a valid number between 0 and 100."
    if marks_val < 0 or marks_val > 100:
        return False, {}, f"Average Marks must be between 0 and 100 (entered: {marks_val})."

    # Study Hours validation
    if study_hours is None or str(study_hours).strip() == "":
        return False, {}, "Study Hours Per Day is required."
    try:
        hours_val = float(study_hours)
    except (ValueError, TypeError):
        return False, {}, "Study Hours Per Day must be a valid number between 0 and 24."
    if hours_val < 0 or hours_val > 24:
        return False, {}, f"Study Hours Per Day must be between 0 and 24 (entered: {hours_val})."

    # Assignments validation
    if assignments is None:
        return False, {}, "Assignment status is required ('Yes' or 'No')."
    assign_str = str(assignments).strip().capitalize()
    if assign_str not in ["Yes", "No"]:
        return False, {}, "Assignments Submitted must be selected as 'Yes' or 'No'."

    # Round whole floats to int if equivalent for cleaner display
    att_display = int(att_val) if att_val.is_integer() else att_val
    marks_display = int(marks_val) if marks_val.is_integer() else marks_val
    hours_display = int(hours_val) if hours_val.is_integer() else hours_val

    validated = {
        "name": cleaned_name,
        "attendance": att_display,
        "marks": marks_display,
        "study_hours": hours_display,
        "assignments": assign_str
    }
    return True, validated, ""


def generate_predicates(data: Dict[str, Any]) -> Tuple[List[str], List[Dict[str, str]]]:
    """
    Transforms raw numerical/categorical data into logical predicates using exact thresholds:
    - Attendance >= 75: HighAttendance, < 75: LowAttendance
    - Marks >= 75: HighMarks, >= 50 and < 75: AverageMarks, < 50: LowMarks
    - Study hours >= 3: HighStudyHours, < 3: LowStudyHours
    - Assignments: Yes -> AssignmentsDone, No -> AssignmentsPending
    
    Returns:
    - raw_predicates: list of string tokens for rule matching
    - formal_predicates: detailed list with formal predicate logic notation, e.g. HighAttendance(name)
    """
    name = data["name"]
    att = data["attendance"]
    marks = data["marks"]
    hours = data["study_hours"]
    assign = data["assignments"]

    raw = []
    formal = []

    # 1. Attendance predicate
    if att >= 75:
        raw.append("HighAttendance")
        formal.append({
            "token": "HighAttendance",
            "logic": f"HighAttendance({name})",
            "condition": f"Attendance = {att}% (>= 75%)",
            "meaning": "Student maintains adequate classroom attendance."
        })
    else:
        raw.append("LowAttendance")
        formal.append({
            "token": "LowAttendance",
            "logic": f"LowAttendance({name})",
            "condition": f"Attendance = {att}% (< 75%)",
            "meaning": "Student falls below the mandatory 75% attendance threshold."
        })

    # 2. Marks predicate
    if marks >= 75:
        raw.append("HighMarks")
        formal.append({
            "token": "HighMarks",
            "logic": f"HighMarks({name})",
            "condition": f"Average Marks = {marks}% (>= 75%)",
            "meaning": "Student demonstrates high academic achievement."
        })
    elif marks >= 50:
        raw.append("AverageMarks")
        formal.append({
            "token": "AverageMarks",
            "logic": f"AverageMarks({name})",
            "condition": f"Average Marks = {marks}% (50% to 74%)",
            "meaning": "Student displays average academic performance."
        })
    else:
        raw.append("LowMarks")
        formal.append({
            "token": "LowMarks",
            "logic": f"LowMarks({name})",
            "condition": f"Average Marks = {marks}% (< 50%)",
            "meaning": "Student falls below passing threshold into the low marks bracket."
        })

    # 3. Study hours predicate
    if hours >= 3:
        raw.append("HighStudyHours")
        formal.append({
            "token": "HighStudyHours",
            "logic": f"HighStudyHours({name})",
            "condition": f"Study Hours = {hours} hrs/day (>= 3 hrs)",
            "meaning": "Student dedicates substantial daily hours to independent study."
        })
    else:
        raw.append("LowStudyHours")
        formal.append({
            "token": "LowStudyHours",
            "logic": f"LowStudyHours({name})",
            "condition": f"Study Hours = {hours} hrs/day (< 3 hrs)",
            "meaning": "Student dedicates fewer than 3 hours daily to self-study."
        })

    # 4. Assignment predicate
    if assign == "Yes":
        raw.append("AssignmentsDone")
        formal.append({
            "token": "AssignmentsDone",
            "logic": f"AssignmentsDone({name})",
            "condition": "Assignments Submitted = Yes",
            "meaning": "Student has completed and submitted all required coursework."
        })
    else:
        raw.append("AssignmentsPending")
        formal.append({
            "token": "AssignmentsPending",
            "logic": f"AssignmentsPending({name})",
            "condition": "Assignments Submitted = No",
            "meaning": "Student has pending or overdue assignments."
        })

    return raw, formal


def run_inference(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Executes Forward-Chaining Inference over the Knowledge Base:
    1. Generates predicates (working memory facts)
    2. Matches rule antecedent conditions against the fact set
    3. Fires matching rules and collects conclusions & advice
    4. Applies priority resolution to determine the singular Overall Status
    5. Compiles reasoning trace for the Explanation Facility
    """
    raw_facts, formal_facts = generate_predicates(data)
    fact_set = set(raw_facts)

    fired_rules = []
    conclusions = []
    recommendations = []
    explanation_steps = []

    # Step-by-step trace of inference
    for rule in KNOWLEDGE_BASE:
        conditions = rule["conditions"]
        is_satisfied = all(cond in fact_set for cond in conditions)
        
        step_info = {
            "rule_id": rule["id"],
            "conditions": rule["conditions_text"],
            "satisfied": is_satisfied,
            "conclusion": rule["conclusion"],
            "missing": [c for c in conditions if c not in fact_set]
        }
        explanation_steps.append(step_info)

        if is_satisfied:
            fired_rules.append({
                "id": rule["id"],
                "name": rule["name"],
                "if_condition": rule["conditions_text"],
                "then_conclusion": rule["conclusion"],
                "advice": rule["advice"]
            })
            conclusions.append(rule["conclusion"])
            recommendations.append({
                "rule_id": rule["id"],
                "conclusion": rule["conclusion"],
                "advice": rule["advice"]
            })

    # Overall Status selection based on exact priority order
    overall_status = "No specific status found"
    for status_candidate in STATUS_PRIORITY:
        if status_candidate in conclusions:
            overall_status = status_candidate
            break

    # Determine status severity / badge type for UI styling
    status_tone = "neutral"
    if overall_status == "Excellent Student":
        status_tone = "success"
    elif overall_status in ["At Risk", "Attendance Shortage"]:
        status_tone = "danger"
    elif overall_status in ["Needs Better Study Method", "Needs Improvement", "Incomplete Assignments", "Talented but Irregular"]:
        status_tone = "warning"
    elif overall_status == "Satisfactory Student":
        status_tone = "info"

    return {
        "student_name": data["name"],
        "inputs": data,
        "raw_facts": raw_facts,
        "facts": formal_facts,
        "fired_rules": fired_rules,
        "conclusions": conclusions,
        "recommendations": recommendations,
        "overall_status": overall_status,
        "status_tone": status_tone,
        "explanation_steps": explanation_steps,
        "excellence_roadmap": compute_excellence_roadmap(data, raw_facts),
        "total_rules_evaluated": len(KNOWLEDGE_BASE),
        "total_rules_fired": len(fired_rules)
    }


def compute_excellence_roadmap(data: Dict[str, Any], raw_facts: List[str]) -> Dict[str, Any]:
    """
    Computes deterministic threshold gaps toward Rule R2 (Excellent Student):
    IF HighAttendance AND HighMarks AND AssignmentsDone THEN Excellent Student.
    Also tracks Study Hours (>= 3) as supporting predicate alignment.
    """
    att = data["attendance"]
    marks = data["marks"]
    hours = data["study_hours"]
    assign = data["assignments"]
    fact_set = set(raw_facts)

    att_gap = round(75 - att, 2) if att < 75 else 0
    if isinstance(att_gap, float) and att_gap.is_integer():
        att_gap = int(att_gap)

    marks_gap = round(75 - marks, 2) if marks < 75 else 0
    if isinstance(marks_gap, float) and marks_gap.is_integer():
        marks_gap = int(marks_gap)

    hours_gap = round(3 - hours, 2) if hours < 3 else 0
    if isinstance(hours_gap, float) and hours_gap.is_integer():
        hours_gap = int(hours_gap)

    r2_checks = [
        {
            "predicate": "HighAttendance",
            "threshold": ">= 75%",
            "current": f"{att}%",
            "met": "HighAttendance" in fact_set,
            "action": "Target met" if att >= 75 else f"Increase attendance by +{att_gap}% to reach 75%"
        },
        {
            "predicate": "HighMarks",
            "threshold": ">= 75%",
            "current": f"{marks}%",
            "met": "HighMarks" in fact_set,
            "action": "Target met" if marks >= 75 else f"Increase average marks by +{marks_gap}% to reach 75%"
        },
        {
            "predicate": "AssignmentsDone",
            "threshold": "Yes",
            "current": assign,
            "met": "AssignmentsDone" in fact_set,
            "action": "Target met" if assign == "Yes" else "Change Assignments Submitted from No to Yes"
        }
    ]

    met_count = sum(1 for item in r2_checks if item["met"])
    readiness_pct = round((met_count / len(r2_checks)) * 100)

    supporting_study = {
        "predicate": "HighStudyHours",
        "threshold": ">= 3 hrs/day",
        "current": f"{hours} hrs/day",
        "met": "HighStudyHours" in fact_set,
        "action": "Consistent daily study habit" if hours >= 3 else f"Add +{hours_gap} hrs/day to avoid LowStudyHours"
    }

    return {
        "target_rule": "R2",
        "target_status": "Excellent Student",
        "conditions_met": met_count,
        "total_conditions": len(r2_checks),
        "readiness_pct": readiness_pct,
        "r2_checks": r2_checks,
        "supporting_study": supporting_study
    }


def analyze_batch(records: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Runs validation and forward-chaining inference across multiple student records
    to produce class-level status distribution and rule firing frequencies.
    """
    results = []
    errors = []
    status_counts: Dict[str, int] = {}
    rule_counts: Dict[str, int] = {r["id"]: 0 for r in KNOWLEDGE_BASE}

    total_att = 0.0
    total_marks = 0.0
    total_hours = 0.0

    for idx, rec in enumerate(records):
        ok, validated, err = validate_student_inputs(
            rec.get("name", ""),
            rec.get("attendance", ""),
            rec.get("marks", ""),
            rec.get("study_hours", ""),
            rec.get("assignments", "")
        )
        if not ok:
            errors.append({"row": idx + 1, "name": rec.get("name", "Row " + str(idx + 1)), "error": err})
            continue

        inf = run_inference(validated)
        results.append(inf)

        status = inf["overall_status"]
        status_counts[status] = status_counts.get(status, 0) + 1
        for rule in inf["fired_rules"]:
            rule_counts[rule["id"]] = rule_counts.get(rule["id"], 0) + 1

        total_att += validated["attendance"]
        total_marks += validated["marks"]
        total_hours += validated["study_hours"]

    count = len(results)
    summary = {
        "total_analyzed": count,
        "total_errors": len(errors),
        "avg_attendance": round(total_att / count, 1) if count else 0,
        "avg_marks": round(total_marks / count, 1) if count else 0,
        "avg_study_hours": round(total_hours / count, 1) if count else 0,
        "status_counts": status_counts,
        "rule_counts": rule_counts
    }

    return {
        "results": results,
        "errors": errors,
        "summary": summary
    }

