"""One-time migration script to move comma-separated evidence ID fields
into the new association tables and relationships.

Run with:
    python scripts/migrate_evidence_associations.py

Ensure your virtualenv is active and `DATABASE_URI` env var points to the target DB.
"""
from src.backend.server import app
from src.database.db_init import db
from src.backend.models.analysis_model import (
    AnalysisReport,
    PatternAnalysis,
    ProbabilityAssessment,
)
from src.backend.models.evidence_model import Evidence


def parse_ids(field):
    if not field:
        return []
    if isinstance(field, list):
        return [int(x) for x in field]
    if isinstance(field, str):
        return [int(s.strip()) for s in field.split(',') if s.strip()]
    return []


def migrate_reports():
    reports = AnalysisReport.query.all()
    migrated = 0
    for r in reports:
        ids = parse_ids(r.supporting_evidence_ids)
        for eid in ids:
            ev = Evidence.query.get(eid)
            if ev and ev not in r.supporting_evidence:
                r.supporting_evidence.append(ev)
                migrated += 1
    db.session.commit()
    print(f"Migrated {migrated} report↔evidence links")


def migrate_patterns():
    patterns = PatternAnalysis.query.all()
    migrated = 0
    for p in patterns:
        ids = parse_ids(p.evidence_ids)
        for eid in ids:
            ev = Evidence.query.get(eid)
            if ev and ev not in p.evidences:
                p.evidences.append(ev)
                migrated += 1
    db.session.commit()
    print(f"Migrated {migrated} pattern↔evidence links")


def migrate_probabilities():
    assessments = ProbabilityAssessment.query.all()
    s_migrated = 0
    c_migrated = 0
    for a in assessments:
        s_ids = parse_ids(a.supporting_evidence_ids)
        for eid in s_ids:
            ev = Evidence.query.get(eid)
            if ev and ev not in a.supporting_evidence:
                a.supporting_evidence.append(ev)
                s_migrated += 1

        c_ids = parse_ids(a.conflicting_evidence_ids)
        for eid in c_ids:
            ev = Evidence.query.get(eid)
            if ev and ev not in a.conflicting_evidence:
                a.conflicting_evidence.append(ev)
                c_migrated += 1
    db.session.commit()
    print(f"Migrated {s_migrated} supporting and {c_migrated} conflicting evidence links for probabilities")


def main():
    with app.app_context():
        migrate_reports()
        migrate_patterns()
        migrate_probabilities()


if __name__ == '__main__':
    main()
