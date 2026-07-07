import datetime
import uuid
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from app.db import Base, engine, get_db
from app import models, schemas
from app.engine.core import ASTAnalysisEngine

# Initialize DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CodeCompass API", version="1.0.0")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine_instance = ASTAnalysisEngine()

@app.post("/api/v1/analyze", response_model=schemas.AnalyzeResponse)
def analyze_code(request: schemas.AnalyzeRequest, db: Session = Depends(get_db)):
    # 1. Determine Session
    session_id = request.session_id
    if not session_id:
        session_id = str(uuid.uuid4())
        db_session = models.Session(session_id=session_id)
        db.add(db_session)
        db.commit()
    else:
        # Check if session exists, create if not
        db_session = db.query(models.Session).filter(models.Session.session_id == session_id).first()
        if not db_session:
            db_session = models.Session(session_id=session_id)
            db.add(db_session)
            db.commit()
        else:
            db_session.last_active_at = datetime.datetime.utcnow()
            db.commit()

    # 2. Run AST Analysis
    diagnostics = engine_instance.analyze(request.source_code)
    
    # 3. Determine status (failed if syntactically incorrect)
    has_syntax_error = any(issue["rule_id"] == "JAVA_SYNTAX_ERROR" for issue in diagnostics)
    submission_status = "FAILED" if has_syntax_error else "COMPLETED"
    parse_error_msg = diagnostics[0]["description"] if has_syntax_error else None

    # 4. Save Submission
    submission_id = str(uuid.uuid4())
    db_submission = models.Submission(
        submission_id=submission_id,
        session_id=session_id,
        source_code=request.source_code,
        status=submission_status,
        parse_error_details=parse_error_msg,
        analyzed_at=datetime.datetime.utcnow()
    )
    db.add(db_submission)
    db.commit()

    # 5. Save Diagnostic Issues
    for issue in diagnostics:
        db_issue = models.DiagnosticIssue(
            submission_id=submission_id,
            rule_id=issue["rule_id"],
            line_number=issue["line"],
            column_number=issue["column"],
            severity=issue["severity"],
            message=issue["title"] + ": " + issue["description"],
            replacement_snippet=issue.get("example_good", "")
        )
        db.add(db_issue)
    db.commit()

    # 6. Format Response
    return schemas.AnalyzeResponse(
        submission_id=submission_id,
        session_id=session_id,
        status=submission_status,
        analyzed_at=db_submission.analyzed_at,
        diagnostics=[
            schemas.DiagnosticIssueSchema(
                rule_id=issue["rule_id"],
                severity=issue["severity"],
                title=issue["title"],
                line=issue["line"],
                column=issue["column"],
                description=issue["description"],
                suggested_fix=issue["suggested_fix"],
                example_bad=issue["example_bad"],
                example_good=issue["example_good"]
            ) for issue in diagnostics
        ]
    )

@app.get("/api/v1/sessions/{session_id}", response_model=schemas.SessionDetailsResponse)
def get_session_details(session_id: str, db: Session = Depends(get_db)):
    db_session = db.query(models.Session).filter(models.Session.session_id == session_id).first()
    if not db_session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found"
        )
        
    submissions_summary = []
    for sub in db_session.submissions:
        issue_count = db.query(models.DiagnosticIssue).filter(models.DiagnosticIssue.submission_id == sub.submission_id).count()
        submissions_summary.append(
            schemas.SubmissionSummarySchema(
                submission_id=sub.submission_id,
                status=sub.status,
                analyzed_at=sub.analyzed_at,
                issue_count=issue_count
            )
        )
        
    # Sort submissions by newest first
    submissions_summary.sort(key=lambda x: x.analyzed_at, reverse=True)

    return schemas.SessionDetailsResponse(
        session_id=db_session.session_id,
        created_at=db_session.created_at,
        submissions=submissions_summary
    )

@app.get("/api/v1/submissions/{submission_id}", response_model=schemas.AnalyzeResponse)
def get_submission_details(submission_id: str, db: Session = Depends(get_db)):
    db_sub = db.query(models.Submission).filter(models.Submission.submission_id == submission_id).first()
    if not db_sub:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )

    # Reconstruct diagnostics list from stored records
    db_issues = db.query(models.DiagnosticIssue).filter(models.DiagnosticIssue.submission_id == submission_id).all()
    diagnostics = []
    
    # Reload registry metadata to populate full fields
    engine_instance = ASTAnalysisEngine()
    
    for db_issue in db_issues:
        rule_meta = engine_instance.registry.get(db_issue.rule_id, {})
        # Split message if stored combined
        desc = db_issue.message
        if ": " in desc:
            title, desc = desc.split(": ", 1)
        else:
            title = rule_meta.get("title", db_issue.rule_id)
            
        diagnostics.append(
            schemas.DiagnosticIssueSchema(
                rule_id=db_issue.rule_id,
                severity=db_issue.severity,
                title=title,
                line=db_issue.line_number,
                column=db_issue.column_number,
                description=desc,
                suggested_fix=rule_meta.get("suggested_fix", ""),
                example_bad=rule_meta.get("example_bad", ""),
                example_good=db_issue.replacement_snippet or rule_meta.get("example_good", "")
            )
        )
        
    diagnostics.sort(key=lambda x: x.line)

    return schemas.AnalyzeResponse(
        submission_id=db_sub.submission_id,
        session_id=db_sub.session_id,
        status=db_sub.status,
        analyzed_at=db_sub.analyzed_at,
        diagnostics=diagnostics
    )
