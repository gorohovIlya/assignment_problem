use pyo3::prelude::*;

pub mod result;
pub mod solver;
pub mod step;

use result::AssignmentResult;
use step::Step;

#[pyfunction]
#[pyo3(signature = (matrix, maximize = false))]
fn solve_with_steps(matrix: Vec<Vec<f64>>, maximize: bool) -> PyResult<AssignmentResult> {
    solver::solve(matrix, maximize).map_err(|err| pyo3::exceptions::PyValueError::new_err(err))
}

#[pymodule]
fn assignment_problem(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<Step>()?;
    m.add_class::<AssignmentResult>()?;
    m.add_function(wrap_pyfunction!(solve_with_steps, m)?)?;
    Ok(())
}
