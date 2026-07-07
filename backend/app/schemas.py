from pydantic import BaseModel, Field
from typing import List, Optional
import datetime

class DiagnosticIssueSchema(BaseModel):
    rule_id: str
    severity: str
    title: str
    line: int
    column: int
    description: str
    suggested_fix: str
    example_bad: str
    example_good: str

    class Config:
        from_attributes = True

class AnalyzeRequest(BaseModel):
    source_code: str
    session_id: Optional[str] = None

class AnalyzeResponse(BaseModel):
    submission_id: str
    session_id: str
    status: str
    analyzed_at: datetime.datetime
    diagnostics: List[DiagnosticIssueSchema]

class SubmissionSummarySchema(BaseModel):
    submission_id: str
    status: str
    analyzed_at: datetime.datetime
    issue_count: int

    class Config:
        from_attributes = True

class SessionDetailsResponse(BaseModel):
    session_id: str
    created_at: datetime.datetime
    submissions: List[SubmissionSummarySchema]
