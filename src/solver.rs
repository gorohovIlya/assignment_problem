use grid::Grid;
use step::Step;

pub fn row_reduction(grid: &mut Grid<f64>) {
    for i in 0..grid.rows() {
        let mut min_val = f64::INFINITY;
        for j in 0..grid.cols() {
            if grid[(i, j)] < min_val {
                min_val = grid[(i, j)];
            }
        }
        if min_val.is_finite() && min_val.abs() > 1e-12 {
            for j in 0..grid.cols() {
                grid[(i, j)] -= min_val;
            }
        }
    }
}

pub fn col_reduction(grid: &mut Grid<f64>) {
    for i in 0..grid.cols() {
        let mut min_val = f64::INFINITY;
        for j in 0..grid.rows() {
            if grid[(j, i)] < min_val {
                min_val = grid[(j, i)]
            }
        }
        if min_val.is_finite() && min_val.abs() > 1e-12 {
            for j in 0..grid.rows() {
                grid[(j, i)] -= min_val
            }
        }
    }
}

pub fn
