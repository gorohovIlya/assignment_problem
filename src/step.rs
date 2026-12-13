use grid::Grid;
use pyo3::prelude::*;

#[pyclass(get_all, skip_from_py_object)]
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
        title: impl Into<String>,
        description: impl Into<String>,
    ) -> Self {
        let mut matrix = Vec::with_capacity(grid.rows());
        for r in 0..grid.rows() {
            let mut row = Vec::with_capacity(grid.cols());
            for c in 0..grid.cols() {
                row.push(grid[(r, c)]);
            }
            matrix.push(row);
        }

        Self {
            number,
            matrix,
            covered_rows,
            covered_cols,
            starred_zeros,
            primed_zeros,
            title: title.into(),
            description: description.into(),
        }
    }
}
