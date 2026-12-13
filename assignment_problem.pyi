class Step:
    number: int
    matrix: list[list[float]]
    covered_rows: list[int]
    covered_cols: list[int]
    starred_zeros: list[tuple[int, int]]
    primed_zeros: list[tuple[int, int]]
    title: str
    description: str

class AssignmentResult:
    total_cost: float
    assignments: list[tuple[int, int]]
    steps: list[Step]

def solve_with_steps(
    matrix: list[list[float]],
    maximize: bool = False,
) -> AssignmentResult: ...
