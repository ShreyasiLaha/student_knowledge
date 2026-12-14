"""
Integration and End-to-End Tests for Flask Web Application
Tests routes, templates, form submissions, API endpoints, sample data,
and boundary conditions.
"""

import unittest
import json
from app import app
from expert_engine import SAMPLE_DATA

class TestWebApp(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        self.client.testing = True

    def test_landing_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("Student Knowledge-Based", html)
        self.assertIn("Expert System", html)
        self.assertIn("An Intelligent Rule-Based Academic Analysis System", html)
        self.assertIn("How It Works", html)
        self.assertIn("Key Features", html)
        self.assertIn("AI Concepts Used", html)
        self.assertIn("Explore System", html)

    def test_dashboard_get(self):
        response = self.client.get('/dashboard')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("Student Input Form", html)
        self.assertIn("Student Name", html)
        self.assertIn("Attendance Percentage (%)", html)
        self.assertIn("Average Marks (%)", html)
        self.assertIn("Study Hours Per Day (hrs)", html)
        self.assertIn("Assignments Submitted", html)
        self.assertIn("Analyze", html)
        self.assertIn("Clear", html)
        self.assertIn("Sample Demonstration Records", html)

    def test_dashboard_post_sample_1(self):
        # Sample 1: Riya (90, 85, 4, Yes) -> Excellent Student (R2)
        response = self.client.post('/dashboard', data={
            'name': 'Riya',
            'attendance': '90',
            'marks': '85',
            'study_hours': '4',
            'assignments': 'Yes'
        })
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("Riya", html)
        self.assertIn("Excellent Student", html)
        self.assertIn("HighAttendance(Riya)", html)
        self.assertIn("HighMarks(Riya)", html)
        self.assertIn("HighStudyHours(Riya)", html)
        self.assertIn("AssignmentsDone(Riya)", html)
        self.assertIn("R2", html)
        self.assertIn("Great work! Try advanced topics, projects or competitions.", html)

    def test_dashboard_post_sample_2(self):
        # Sample 2: Arjun (40, 35, 1, No) -> At Risk (R1, R3, R6)
        response = self.client.post('/dashboard', data={
            'name': 'Arjun',
            'attendance': '40',
            'marks': '35',
            'study_hours': '1',
            'assignments': 'No'
        })
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("Arjun", html)
        self.assertIn("At Risk", html)
        self.assertIn("R1", html)
        self.assertIn("R3", html)
        self.assertIn("R6", html)
        self.assertIn("LowAttendance(Arjun)", html)
        self.assertIn("LowMarks(Arjun)", html)
        self.assertIn("LowStudyHours(Arjun)", html)
        self.assertIn("AssignmentsPending(Arjun)", html)

    def test_api_analyze_json(self):
        # Sample 3: Meera (80, 30, 4, Yes) -> Needs Better Study Method (R4)
        response = self.client.post(
            '/api/analyze',
            data=json.dumps({
                'name': 'Meera',
                'attendance': 80,
                'marks': 30,
                'study_hours': 4,
                'assignments': 'Yes'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['overall_status'], "Needs Better Study Method")
        fired_ids = [r['id'] for r in data['data']['fired_rules']]
        self.assertEqual(fired_ids, ["R4"])

    def test_api_analyze_sample_4(self):
        # Sample 4: Kabir (85, 60, 2, Yes) -> Satisfactory Student (R5)
        response = self.client.post(
            '/api/analyze',
            data=json.dumps({
                'name': 'Kabir',
                'attendance': 85,
                'marks': 60,
                'study_hours': 2,
                'assignments': 'Yes'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['overall_status'], "Satisfactory Student")
        fired_ids = [r['id'] for r in data['data']['fired_rules']]
        self.assertEqual(fired_ids, ["R5"])

    def test_api_validation_errors(self):
        # Out-of-bounds Attendance (> 100)
        resp1 = self.client.post(
            '/api/analyze',
            data=json.dumps({
                'name': 'Test',
                'attendance': 120,
                'marks': 50,
                'study_hours': 3,
                'assignments': 'Yes'
            }),
            content_type='application/json'
        )
        self.assertEqual(resp1.status_code, 400)
        data1 = resp1.get_json()
        self.assertFalse(data1['success'])
        self.assertIn("Attendance must be between 0 and 100", data1['error'])

        # Out-of-bounds Study Hours (> 24)
        resp2 = self.client.post(
            '/api/analyze',
            data=json.dumps({
                'name': 'Test',
                'attendance': 80,
                'marks': 50,
                'study_hours': 28,
                'assignments': 'Yes'
            }),
            content_type='application/json'
        )
        self.assertEqual(resp2.status_code, 400)
        data2 = resp2.get_json()
        self.assertFalse(data2['success'])
        self.assertIn("Study Hours Per Day must be between 0 and 24", data2['error'])

        # Non-numeric
        resp3 = self.client.post(
            '/api/analyze',
            data=json.dumps({
                'name': 'Test',
                'attendance': "invalid",
                'marks': 50,
                'study_hours': 3,
                'assignments': 'Yes'
            }),
            content_type='application/json'
        )
        self.assertEqual(resp3.status_code, 400)

    def test_knowledge_page(self):
        response = self.client.get('/knowledge')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("What is an Expert System?", html)
        self.assertIn("Knowledge Base", html)
        self.assertIn("Working Memory (Facts)", html)
        self.assertIn("Inference Engine", html)
        self.assertIn("Predicate Logic", html)
        self.assertIn("Production Rules", html)
        self.assertIn("Forward Chaining", html)
        self.assertIn("Explanation Facility", html)
        # Verify 8 rules in table
        for r_id in ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"]:
            self.assertIn(r_id, html)
        self.assertIn("Attendance Shortage", html)
        self.assertIn("Excellent Student", html)
        self.assertIn("At Risk", html)
        self.assertIn("Needs Better Study Method", html)
        self.assertIn("Satisfactory Student", html)
        self.assertIn("Incomplete Assignments", html)
        self.assertIn("Talented but Irregular", html)
        self.assertIn("Needs Improvement", html)

    def test_samples_endpoint(self):
        response = self.client.get('/api/samples')
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data['success'])
        self.assertEqual(len(data['samples']), 4)

    def test_smart_analysis_page(self):
        response = self.client.get('/smart-analysis')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("Smart Student Analysis System", html)
        self.assertIn("Interactive What-If Controls", html)
        self.assertIn("Batch Class Analyzer", html)

    def test_api_analyze_roadmap(self):
        # Kabir (85, 60, 2, Yes) -> 2 of 3 R2 conditions met (HighAttendance, AssignmentsDone; needs +15% marks)
        response = self.client.post(
            '/api/analyze',
            data=json.dumps({
                'name': 'Kabir',
                'attendance': 85,
                'marks': 60,
                'study_hours': 2,
                'assignments': 'Yes'
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        roadmap = response.get_json()['data']['excellence_roadmap']
        self.assertEqual(roadmap['conditions_met'], 2)
        self.assertEqual(roadmap['total_conditions'], 3)
        self.assertEqual(roadmap['readiness_pct'], 67)

    def test_api_batch_analyze(self):
        response = self.client.post(
            '/api/batch-analyze',
            data=json.dumps({
                'students': [
                    {'name': 'Riya', 'attendance': 90, 'marks': 85, 'study_hours': 4, 'assignments': 'Yes'},
                    {'name': 'Arjun', 'attendance': 40, 'marks': 35, 'study_hours': 1, 'assignments': 'No'},
                    {'name': 'BadRow', 'attendance': 150, 'marks': 50, 'study_hours': 3, 'assignments': 'Yes'}
                ]
            }),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()['data']
        self.assertEqual(payload['summary']['total_analyzed'], 2)
        self.assertEqual(payload['summary']['total_errors'], 1)
        self.assertEqual(payload['summary']['status_counts']['Excellent Student'], 1)
        self.assertEqual(payload['summary']['status_counts']['At Risk'], 1)

    def test_loading_page(self):
        response = self.client.get('/loading')
        self.assertEqual(response.status_code, 200)
        html = response.data.decode('utf-8')
        self.assertIn("book-3d", html)
        self.assertIn("turning-page", html)
        self.assertIn("bottom-loading-track", html)

    def test_api_health_and_404(self):
        health = self.client.get('/api/health')
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()['status'], 'ok')
        self.assertEqual(health.get_json()['rules'], 8)

        missing = self.client.get('/nonexistent-route-check')
        self.assertEqual(missing.status_code, 404)
        self.assertIn("8 Rules", missing.data.decode('utf-8'))

    def test_vercel_entrypoint_and_config(self):
        import os
        from api.index import app as vercel_app
        client = vercel_app.test_client()
        self.assertEqual(client.get('/').status_code, 200)
        css_resp = client.get('/static/css/style.css')
        self.assertEqual(css_resp.status_code, 200)
        css_resp.close()

        vercel_cfg_path = os.path.join(os.path.dirname(__file__), 'vercel.json')
        with open(vercel_cfg_path, 'r', encoding='utf-8') as f:
            cfg = json.load(f)
        self.assertEqual(cfg['rewrites'][0]['destination'], '/api/index')
        self.assertIn('api/index.py', cfg['functions'])

        # Verify public/static assets exist and match static/ for Vercel CDN
        root_dir = os.path.dirname(__file__)
        for rel in ['css/style.css', 'js/script.js', 'js/smart_analysis.js']:
            src_path = os.path.join(root_dir, 'static', rel)
            pub_path = os.path.join(root_dir, 'public', 'static', rel)
            self.assertTrue(os.path.exists(pub_path), f"Missing {pub_path}")
            with open(src_path, 'rb') as f1, open(pub_path, 'rb') as f2:
                self.assertEqual(f1.read(), f2.read(), f"Mismatch for {rel}")


if __name__ == '__main__':
    unittest.main()

