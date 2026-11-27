from core.trace import NullRecorder, SearchStep, StepKind, TraceRecorder


def _step():
    return SearchStep(StepKind.START, "Arad fringe'e eklendi.", selected="Arad")


def test_trace_recorder_keeps_steps_in_order():
    rec = TraceRecorder()
    rec.record(_step)
    rec.record(lambda: SearchStep(StepKind.GOAL, "Hedef bulundu."))
    assert [s.kind for s in rec.trace] == [StepKind.START, StepKind.GOAL]
    assert rec.trace[0].selected == "Arad"


def test_null_recorder_never_builds_the_step():
    calls = []
    NullRecorder().record(lambda: calls.append(1) or _step())
    assert calls == []
