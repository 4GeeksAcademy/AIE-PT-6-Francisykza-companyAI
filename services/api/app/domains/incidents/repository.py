"""Guarda el último análisis. Es lo único que sabe DÓNDE se guarda.

Ahora es memoria del proceso: sirve para un solo servidor y se pierde al reiniciarlo.
Cuando haya base de datos, solo hay que cambiar este archivo.
"""

from __future__ import annotations

import threading
from typing import Optional

from incident_analysis import AnalysisResult


class LatestAnalysisRepository:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._result: Optional[AnalysisResult] = None

    def save(self, result: AnalysisResult) -> None:
        with self._lock:
            self._result = result

    def latest(self) -> Optional[AnalysisResult]:
        with self._lock:
            return self._result


repository = LatestAnalysisRepository()
