use grid::Grid;
use pyo3::prelude::*;

#[pyclass(get_all)]
#[derive(Clone, Debug)]
pub struct Step {
    pub number: usize,
    pub matrix: Vec<Vec<f64>>,
    pub covered_rows: Vec<usize>,
    pub covered_cols: Vec<usize>,
    pub starred_zeros: Vec<(usize, usize)>,
    pub primed_zeros: Vec<(usize, usize)>,
    pub title: String,
    pub description: String,
}

impl Step {
    pub fn new(
        number: usize,
        grid: &Grid<f64>,
        covered_rows: Vec<usize>,
        covered_cols: Vec<usize>,
        starred_zeros: Vec<(usize, usize)>,
        primed_zeros: Vec<(usize, usize)>,
        title: String,
        description: String,
    ) -> Self {
        let matrix = grid.iter_rows().map(|row| row.copied().collect()).collect();

        Self {
            number,
            matrix,
            covered_rows,
            starred_zeros,
            primed_zeros,
            title,
            description,
        }
    }
}
