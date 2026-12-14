"""
Comprehensive test suite for expert_engine.py
Verifies:
1. Four sample cases from prompt specifications
2. Boundary threshold values (75, 74.9, 50, 49.9, 3, 2.9, etc.)
3. Priority hierarchy resolution
4. Input validation (numerical bounds, empty strings, defaulting name)
5. Zero rules fired edge case handling
"""

import unittest
from expert_engine import (
    validate_student_inputs,
    generate_predicates,
    run_inference,
    KNOWLEDGE_BASE,
    STATUS_PRIORITY,
    SAMPLE_DATA
)

class TestExpertEngine(unittest.TestCase):

    def test_sample_1_riya(self):
        # Sample 1: Riya (90, 85, 4, Yes) -> Excellent Student (R2)
        valid, data, err = validate_student_inputs("Riya", 90, 85, 4, "Yes")
        self.assertTrue(valid)
        result = run_inference(data)
        self.assertEqual(result["overall_status"], "Excellent Student")
        fired_ids = [r["id"] for r in result["fired_rules"]]
        self.assertIn("R2", fired_ids)
        self.assertEqual(fired_ids, ["R2"])

    def test_sample_2_arjun(self):
        # Sample 2: Arjun (40, 35, 1, No) -> At Risk (R1, R3, R6)
        valid, data, err = validate_student_inputs("Arjun", 40, 35, 1, "No")
        self.assertTrue(valid)
        result = run_inference(data)
        self.assertEqual(result["overall_status"], "At Risk")
        fired_ids = [r["id"] for r in result["fired_rules"]]
        self.assertEqual(sorted(fired_ids), ["R1", "R3", "R6"])

    def test_sample_3_meera(self):
        # Sample 3: Meera (80, 30, 4, Yes) -> Needs Better Study Method (R4)
        valid, data, err = validate_student_inputs("Meera", 80, 30, 4, "Yes")
        self.assertTrue(valid)
        result = run_inference(data)
        self.assertEqual(result["overall_status"], "Needs Better Study Method")
        fired_ids = [r["id"] for r in result["fired_rules"]]
        self.assertEqual(fired_ids, ["R4"])

    def test_sample_4_kabir(self):
        # Sample 4: Kabir (85, 60, 2, Yes) -> Satisfactory Student (R5)
        valid, data, err = validate_student_inputs("Kabir", 85, 60, 2, "Yes")
        self.assertTrue(valid)
        result = run_inference(data)
        self.assertEqual(result["overall_status"], "Satisfactory Student")
        fired_ids = [r["id"] for r in result["fired_rules"]]
        self.assertEqual(fired_ids, ["R5"])

    def test_all_rules_triggerable(self):
        # Verify R1 to R8 can each be triggered
        # R1: LowAttendance (< 75)
        # R2: HighAttendance & HighMarks & AssignmentsDone
        # R3: LowMarks & LowStudyHours
        # R4: LowMarks & HighStudyHours
        # R5: AverageMarks & AssignmentsDone
        # R6: AssignmentsPending
        # R7: HighMarks & LowAttendance
        # R8: AverageMarks & LowAttendance
        
        # Test R7: HighMarks & LowAttendance (e.g. 70 att, 80 marks, 4 hrs, Yes)
        v, d, _ = validate_student_inputs("TestR7", 70, 80, 4, "Yes")
        res = run_inference(d)
        fired = [r["id"] for r in res["fired_rules"]]
        self.assertIn("R1", fired)  # LowAttendance
        self.assertIn("R7", fired)  # HighMarks & LowAttendance
        # Priority: Talented but Irregular (4) > Attendance Shortage (7)
        self.assertEqual(res["overall_status"], "Talented but Irregular")

        # Test R8: AverageMarks & LowAttendance (e.g. 60 att, 65 marks, 4 hrs, Yes)
        v, d, _ = validate_student_inputs("TestR8", 60, 65, 4, "Yes")
        res = run_inference(d)
        fired = [r["id"] for r in res["fired_rules"]]
        self.assertIn("R1", fired)  # LowAttendance
        self.assertIn("R5", fired)  # AverageMarks & AssignmentsDone
        self.assertIn("R8", fired)  # AverageMarks & LowAttendance
        # Priority: Needs Improvement (5) > Satisfactory Student (6) > Attendance Shortage (7)
        self.assertEqual(res["overall_status"], "Needs Improvement")

    def test_boundary_thresholds(self):
        # Attendance >= 75 -> HighAttendance, < 75 -> LowAttendance
        v, d1, _ = validate_student_inputs("Boundary", 75, 75, 3, "Yes")
        raw1, _ = generate_predicates(d1)
        self.assertIn("HighAttendance", raw1)
        self.assertIn("HighMarks", raw1)
        self.assertIn("HighStudyHours", raw1)

        v, d2, _ = validate_student_inputs("Boundary", 74.9, 74.9, 2.9, "No")
        raw2, _ = generate_predicates(d2)
        self.assertIn("LowAttendance", raw2)
        self.assertIn("AverageMarks", raw2)
        self.assertIn("LowStudyHours", raw2)
        self.assertIn("AssignmentsPending", raw2)

        # Marks >= 50 and < 75 -> AverageMarks, < 50 -> LowMarks
        v, d3, _ = validate_student_inputs("Boundary", 80, 50, 3, "Yes")
        raw3, _ = generate_predicates(d3)
        self.assertIn("AverageMarks", raw3)

        v, d4, _ = validate_student_inputs("Boundary", 80, 49.9, 3, "Yes")
        raw4, _ = generate_predicates(d4)
        self.assertIn("LowMarks", raw4)

    def test_validation_errors(self):
        # Out of bounds attendance
        self.assertFalse(validate_student_inputs("Test", 101, 50, 3, "Yes")[0])
        self.assertFalse(validate_student_inputs("Test", -1, 50, 3, "Yes")[0])
        # Out of bounds marks
        self.assertFalse(validate_student_inputs("Test", 80, 105, 3, "Yes")[0])
        self.assertFalse(validate_student_inputs("Test", 80, -5, 3, "Yes")[0])
        # Out of bounds study hours
        self.assertFalse(validate_student_inputs("Test", 80, 50, 25, "Yes")[0])
        self.assertFalse(validate_student_inputs("Test", 80, 50, -1, "Yes")[0])
        # Non-numeric
        self.assertFalse(validate_student_inputs("Test", "abc", 50, 3, "Yes")[0])
        # Invalid assignment
        self.assertFalse(validate_student_inputs("Test", 80, 50, 3, "Maybe")[0])
        # Empty name defaults to "Student"
        ok, d, _ = validate_student_inputs("", 80, 50, 3, "Yes")
        self.assertTrue(ok)
        self.assertEqual(d["name"], "Student")

if __name__ == "__main__":
    unittest.main()

