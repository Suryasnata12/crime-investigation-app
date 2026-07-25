import pytest
from src.analysis_tools.evidence_correlation import find_evidence_correlations
from src.analysis_tools.pattern_detection import detect_patterns
from src.analysis_tools.probability_calculator import calculate_suspect_probabilities


def test_evidence_correlation_basic():
    evidence_data = [
        {'id': 1, 'evidence_number': 'E-001', 'date': '2024-01-01T10:00:00', 'location': '123 Main St', 'description': 'red fabric piece found near door'},
        {'id': 2, 'evidence_number': 'E-002', 'date': '2024-01-01T11:00:00', 'location': '125 Main St', 'description': 'small bloodstain on floor'}
    ]
    correlations = find_evidence_correlations(evidence_data, min_strength=0.0)
    assert isinstance(correlations, list)


def test_pattern_detection_basic():
    evidence_data = [
        {'id': 1, 'evidence_number': 'E-101', 'date': '2024-01-01T08:00:00', 'type': 'photo', 'description': 'front door photo'},
        {'id': 2, 'evidence_number': 'E-102', 'date': '2024-01-01T12:00:00', 'type': 'photo', 'description': 'back door photo'},
        {'id': 3, 'evidence_number': 'E-103', 'date': '2024-01-02T08:00:00', 'type': 'photo', 'description': 'garden photo'}
    ]
    patterns = detect_patterns(evidence_data, min_confidence=0.0)
    assert isinstance(patterns, list)


def test_probability_calculator_basic():
    suspects = [
        {'id': 1, 'name': 'Alice', 'evidence_support': 2},
        {'id': 2, 'name': 'Bob', 'evidence_support': 1}
    ]
    probs = calculate_suspect_probabilities(suspects, prior_prob=0.5)
    assert isinstance(probs, list)
    assert all('suspect_id' in p or 'id' in p for p in probs)
