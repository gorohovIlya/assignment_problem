use crate::step::Step;
use pyo3::prelude::*;

#[pyclass(get_all)]
#[derive(Clone, Debug)]
pub struct AssignmentResult {
    pub total_cost: f64,
    pub assignments: Vec<(usize, usize)>,
    pub steps: Vec<Step>,
}
