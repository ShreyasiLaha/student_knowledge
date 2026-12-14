"""
Flask Web Application for Student Knowledge-Based Expert System
College-level Artificial Intelligence Micro-Project
"""

import os
from flask import Flask, render_template, request, jsonify
from expert_engine import (
    validate_student_inputs,
    run_inference,
    analyze_batch,
    KNOWLEDGE_BASE,
    STATUS_PRIORITY,
    SAMPLE_DATA
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static')
)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'student-expert-system-ai-secret-key-2026')


@app.route('/')
def index():
    """Landing Page: Project Overview, Features, AI Concepts, and Workflow."""
    return render_template(
        'index.html',
        rules_count=len(KNOWLEDGE_BASE),
        samples=SAMPLE_DATA
    )


@app.route('/loading')
def loading_page():
    """Dedicated Loading Page featuring turning book pages and bottom loading line."""
    return render_template('loading.html')


@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    """
    Student Analysis Dashboard & Results Page:
    Supports both traditional Form POST and initial GET rendering.
    """
    analysis_result = None
    form_error = None
    form_values = {
        "name": "",
        "attendance": "",
        "marks": "",
        "study_hours": "",
        "assignments": "Yes"
    }

    if request.method == 'POST':
        raw_name = request.form.get('name', '').strip()
        raw_attendance = request.form.get('attendance', '').strip()
        raw_marks = request.form.get('marks', '').strip()
        raw_study_hours = request.form.get('study_hours', '').strip()
        raw_assignments = request.form.get('assignments', 'Yes').strip()

        form_values = {
            "name": raw_name,
            "attendance": raw_attendance,
            "marks": raw_marks,
            "study_hours": raw_study_hours,
            "assignments": raw_assignments
        }

        is_valid, validated_data, error_msg = validate_student_inputs(
            raw_name,
            raw_attendance,
            raw_marks,
            raw_study_hours,
            raw_assignments
        )

        if not is_valid:
            form_error = error_msg
        else:
            analysis_result = run_inference(validated_data)

    return render_template(
        'dashboard.html',
        result=analysis_result,
        error=form_error,
        form_values=form_values,
        samples=SAMPLE_DATA,
        priority_order=STATUS_PRIORITY
    )


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """
    REST API endpoint for real-time asynchronous analysis from client-side JS.
    """
    data = request.get_json(silent=True) or request.form.to_dict()
    
    raw_name = data.get('name', '')
    raw_attendance = data.get('attendance', '')
    raw_marks = data.get('marks', '')
    raw_study_hours = data.get('study_hours', '')
    raw_assignments = data.get('assignments', 'Yes')

    is_valid, validated_data, error_msg = validate_student_inputs(
        raw_name,
        raw_attendance,
        raw_marks,
        raw_study_hours,
        raw_assignments
    )

    if not is_valid:
        return jsonify({
            "success": False,
            "error": error_msg
        }), 400

    result = run_inference(validated_data)
    return jsonify({
        "success": True,
        "data": result
    })


@app.route('/api/samples', methods=['GET'])
def api_samples():
    """Returns sample benchmark records for one-click testing."""
    return jsonify({
        "success": True,
        "samples": SAMPLE_DATA
    })


@app.route('/smart-analysis')
def smart_analysis():
    """
    Smart Student Analysis System:
    Interactive What-If Rule Simulator, Path to Excellence Gap Diagnostic,
    and Multi-Student Batch Analysis.
    """
    return render_template(
        'smart_analysis.html',
        rules=KNOWLEDGE_BASE,
        samples=SAMPLE_DATA,
        priority_order=STATUS_PRIORITY
    )


@app.route('/api/batch-analyze', methods=['POST'])
def api_batch_analyze():
    """
    REST API endpoint for evaluating multiple student records simultaneously.
    """
    payload = request.get_json(silent=True) or {}
    records = payload.get('students', [])
    if not isinstance(records, list) or len(records) == 0:
        return jsonify({
            "success": False,
            "error": "Provide a non-empty list of student records under 'students'."
        }), 400

    batch_result = analyze_batch(records)
    return jsonify({
        "success": True,
        "data": batch_result
    })


@app.route('/knowledge')
def knowledge():
    """
    Dedicated Knowledge Base, Predicate Logic & Inference Engine Explanation Page.
    """
    return render_template(
        'knowledge.html',
        rules=KNOWLEDGE_BASE,
        priority_order=STATUS_PRIORITY
    )


@app.route('/api/health', methods=['GET'])
def api_health():
    """Health check endpoint for production deployments."""
    return jsonify({"status": "ok", "rules": len(KNOWLEDGE_BASE)})


@app.errorhandler(404)
def page_not_found(e):
    return render_template(
        'index.html',
        rules_count=len(KNOWLEDGE_BASE),
        samples=SAMPLE_DATA,
        error_msg="Page not found. Redirected to Home."
    ), 404


if __name__ == '__main__':
    # Run development server locally
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'
    app.run(host='0.0.0.0', port=port, debug=debug)

