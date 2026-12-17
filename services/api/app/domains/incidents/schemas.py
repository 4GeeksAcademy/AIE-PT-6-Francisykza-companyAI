"""Forma del JSON que devuelve la API (también documenta /docs)."""

from typing import Dict, List, Optional

from pydantic import BaseModel


class CountWithPercentage(BaseModel):
    count: int
    percentage: Optional[float]


class RuleCount(BaseModel):
    rule: str
    description: str
    count: int


class InvalidExample(BaseModel):
    line: int
    incident_id: str
    problems: List[str]


class Satisfaction(BaseModel):
    closed_cases: int
    scored_cases: int
    average: Optional[float]
    distribution: Dict[str, CountWithPercentage]


class AnalysisResponse(BaseModel):
    source_file: str
    total_records: int
    valid_records: int
    invalid_records: int
    invalid_breakdown: List[RuleCount]
    by_category: Dict[str, CountWithPercentage]
    by_status: Dict[str, CountWithPercentage]
    satisfaction: Satisfaction
    invalid_examples: List[InvalidExample]
    invalid_examples_truncated: bool


class ErrorResponse(BaseModel):
    detail: str
