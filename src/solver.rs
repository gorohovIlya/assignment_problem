use crate::result::AssignmentResult;
use crate::step::Step;
use grid::Grid;

const EPS: f64 = 1e-9;

pub fn row_reduction(grid: &mut Grid<f64>) {
    // Редукция по строкам
    for i in 0..grid.rows() {
        let mut min_val = f64::INFINITY;
        for j in 0..grid.cols() {
            if grid[(i, j)] < min_val {
                min_val = grid[(i, j)];
            }
        }
        if min_val.is_finite() && min_val.abs() > EPS {
            for j in 0..grid.cols() {
                grid[(i, j)] -= min_val;
            }
        }
    }
}

pub fn col_reduction(grid: &mut Grid<f64>) {
    // Редукция по столбцам
    for i in 0..grid.cols() {
        let mut min_val = f64::INFINITY;
        for j in 0..grid.rows() {
            if grid[(j, i)] < min_val {
                min_val = grid[(j, i)];
            }
        }
        if min_val.is_finite() && min_val.abs() > EPS {
            for j in 0..grid.rows() {
                grid[(j, i)] -= min_val;
            }
        }
    }
}

pub fn find_initial_stars(grid: &Grid<f64>) -> Vec<(usize, usize)> {
    // Нахождение первоначальных 0*
    let n = grid.rows();
    let mut row_used = vec![false; n];
    let mut col_used = vec![false; n];
    let mut starred = Vec::new();

    for r in 0..n {
        for c in 0..n {
            if grid[(r, c)].abs() < EPS && !row_used[r] && !col_used[c] {
                starred.push((r, c));
                row_used[r] = true;
                col_used[c] = true;
            }
        }
    }
    starred
}

fn save_step(
    steps: &mut Vec<Step>,
    step_num: &mut usize,
    grid: &Grid<f64>,
    covered_rows: &[bool],
    covered_cols: &[bool],
    starred: &[(usize, usize)],
    primed: &[(usize, usize)],
    title: &str,
    description: &str,
) {
    // Сохранение шага вычислений
    let mut rows_idx = Vec::new();
    for i in 0..covered_rows.len() {
        if covered_rows[i] {
            rows_idx.push(i);
        }
    }

    let mut cols_idx = Vec::new();
    for i in 0..covered_cols.len() {
        if covered_cols[i] {
            cols_idx.push(i);
        }
    }

    steps.push(Step::new(
        *step_num,
        grid,
        rows_idx,
        cols_idx,
        starred.to_vec(),
        primed.to_vec(),
        title,
        description,
    ));
    *step_num += 1;
}

pub fn cover_and_augment(
    grid: &mut Grid<f64>,
    steps: &mut Vec<Step>,
    step_num: &mut usize,
) -> Vec<(usize, usize)> {
    // Покрытие нулей
    let n = grid.rows();
    let mut starred = find_initial_stars(grid);
    let mut primed: Vec<(usize, usize)> = Vec::new();
    let mut covered_rows = vec![false; n];
    let mut covered_cols = vec![false; n];

    loop {
        // Покрываем все столбцы, в которых есть 0*
        covered_rows.fill(false);
        covered_cols.fill(false);
        for &(_, c) in &starred {
            covered_cols[c] = true;
        }

        // Подсчёт количества покрытых столбцов
        let mut covered_count = 0;
        for &is_covered in &covered_cols {
            if is_covered {
                covered_count += 1;
            }
        }
        // Если количество покрытых столбцов = n -> решение найдено и равно starred
        if covered_count == n {
            save_step(
                steps,
                step_num,
                grid,
                &covered_rows,
                &covered_cols,
                &starred,
                &primed,
                "Оптимальное назначение найдено",
                "Покрыты все столбцы со звёздными нулями (0*). Алгоритм завершён.",
            );
            return starred;
        }

        loop {
            // Иначе ищем непокрытый нуль
            if let Some((r, c)) = find_uncovered_zero(grid, &covered_rows, &covered_cols) {
                // Если нашли -> отмечаем его как 0'
                primed.push((r, c));

                // Ищем столбец, в котором есть 0*
                let mut found_star_col = None;
                for &(sr, sc) in &starred {
                    if sr == r {
                        found_star_col = Some(sc);
                        break;
                    }
                }
                // Если находим столбец с 0*, снимаем покрытие со столбца и покрываем строку
                if let Some(star_c) = found_star_col {
                    covered_rows[r] = true;
                    covered_cols[star_c] = false;
                } else {
                    // Иначе строим чередующуюся цепь
                    augment_path(&mut starred, &primed, (r, c));
                    primed.clear();
                    save_step(
                        steps,
                        step_num,
                        grid,
                        &covered_rows,
                        &covered_cols,
                        &starred,
                        &primed,
                        "Перестройка паросочетания",
                        "Построена и инвертирована чередующаяся цепь из штрихованных (0') и звёздных (0*) нулей.",
                    );
                    break;
                }
            } else {
                // Непокрытых нулей нет
                save_step(
                    steps,
                    step_num,
                    grid,
                    &covered_rows,
                    &covered_cols,
                    &starred,
                    &primed,
                    "Минимальное покрытие нулей",
                    "Все нули закрыты минимальным числом линий. Ищем минимальный непокрытый элемент.",
                );
                // Находим минимальный непокрытый элемент
                let min_val = find_min_uncovered(grid, &covered_rows, &covered_cols);
                // Вычитаем найденный минимальный элемент из непокрытых элементов и прибавляем там,
                // где вычеркнутые столбцы и строки пересекаются
                for r in 0..n {
                    for c in 0..n {
                        if !covered_rows[r] && !covered_cols[c] {
                            grid[(r, c)] -= min_val;
                        } else if covered_rows[r] && covered_cols[c] {
                            grid[(r, c)] += min_val;
                        }
                    }
                }

                let desc = format!(
                    "Вычли минимум ({:.2}) из непокрытых клеток и прибавили к клеткам на пересечении линий.",
                    min_val
                );
                save_step(
                    steps,
                    step_num,
                    grid,
                    &covered_rows,
                    &covered_cols,
                    &starred,
                    &primed,
                    "Корректировка матрицы",
                    &desc,
                );
            }
        }
    }
}

fn find_uncovered_zero(
    grid: &Grid<f64>,
    covered_rows: &[bool],
    covered_cols: &[bool],
) -> Option<(usize, usize)> {
    for r in 0..grid.rows() {
        if covered_rows[r] {
            continue;
        }
        for c in 0..grid.cols() {
            if !covered_cols[c] && grid[(r, c)].abs() < EPS {
                return Some((r, c));
            }
        }
    }
    None
}

fn find_min_uncovered(grid: &Grid<f64>, covered_rows: &[bool], covered_cols: &[bool]) -> f64 {
    let mut min_val = f64::INFINITY;
    for r in 0..grid.rows() {
        if covered_rows[r] {
            continue;
        }
        for c in 0..grid.cols() {
            if !covered_cols[c] && grid[(r, c)] < min_val {
                min_val = grid[(r, c)];
            }
        }
    }
    min_val
}

fn augment_path(
    starred: &mut Vec<(usize, usize)>,
    primed: &[(usize, usize)],
    start_prime: (usize, usize),
) {
    let mut path = vec![start_prime];

    loop {
        let last_col = path[path.len() - 1].1;

        // Ищем звёздный ноль (0*) в том же столбце
        let mut found_star = None;
        for i in 0..starred.len() {
            if starred[i].1 == last_col {
                found_star = Some(starred[i]);
                break;
            }
        }

        if let Some(star) = found_star {
            path.push(star);

            // Ищем штрихованный ноль 0' в той же строке
            for i in 0..primed.len() {
                if primed[i].0 == star.0 {
                    path.push(primed[i]);
                    break;
                }
            }
        } else {
            break;
        }
    }

    // Инвертируем цепь
    for idx in 0..path.len() {
        let cell = path[idx];
        // нечётные элементы (старые 0*) удаляем из starred,
        if idx % 2 == 1 {
            for i in 0..starred.len() {
                if starred[i] == cell {
                    starred.remove(i);
                    break;
                }
            }
        }
        // чётные элементы (бывшие 0') добавляем в starred
        else {
            starred.push(cell);
        }
    }
}

pub fn solve(input: Vec<Vec<f64>>, maximize: bool) -> Result<AssignmentResult, String> {
    if input.is_empty() || input[0].is_empty() {
        return Err("Матрица не может быть пустой".to_string());
    }

    let orig_rows = input.len();
    let orig_cols = input[0].len();

    for r in 0..orig_rows {
        if input[r].len() != orig_cols {
            return Err("Все строки матрицы должны быть одинаковой длины".to_string());
        }
        for c in 0..orig_cols {
            if !input[r][c].is_finite() {
                return Err(
                    "Матрица содержит некорректные числа (NaN или бесконечность)".to_string(),
                );
            }
        }
    }

    let n = orig_rows.max(orig_cols);
    let mut grid = Grid::new(n, n);
    let mut max_val = f64::NEG_INFINITY;

    for r in 0..orig_rows {
        for c in 0..orig_cols {
            grid[(r, c)] = input[r][c];
            if input[r][c] > max_val {
                max_val = input[r][c];
            }
        }
    }

    let mut steps = Vec::new();
    let mut step_num = 0;
    let empty_cov = vec![false; n];

    // Исходная матрица
    let init_desc = if orig_rows != orig_cols {
        format!(
            "Исходная матрица {}x{} дополнена нулями до квадратной {}x{}.",
            orig_rows, orig_cols, n, n
        )
    } else {
        "Исходная матрица стоимостей.".to_string()
    };
    save_step(
        &mut steps,
        &mut step_num,
        &grid,
        &empty_cov,
        &empty_cov,
        &[],
        &[],
        "Исходная матрица",
        &init_desc,
    );

    // Преобразование для задачи максимизации
    if maximize {
        for r in 0..orig_rows {
            for c in 0..orig_cols {
                grid[(r, c)] = max_val - grid[(r, c)];
            }
        }
        save_step(
            &mut steps,
            &mut step_num,
            &grid,
            &empty_cov,
            &empty_cov,
            &[],
            &[],
            "Преобразование к задаче минимизации",
            &format!(
                "Каждый элемент вычтен из максимального элемента матрицы ({:.2}).",
                max_val
            ),
        );
    }

    // Редукция строк
    row_reduction(&mut grid);
    save_step(
        &mut steps,
        &mut step_num,
        &grid,
        &empty_cov,
        &empty_cov,
        &[],
        &[],
        "Редукция строк",
        "Из каждой строки вычтен минимальный элемент.",
    );

    // Редукция столбцов
    col_reduction(&mut grid);
    save_step(
        &mut steps,
        &mut step_num,
        &grid,
        &empty_cov,
        &empty_cov,
        &[],
        &[],
        "Редукция столбцов",
        "Из каждого столбца вычтен минимальный элемент.",
    );

    // Основной цикл венгерского алгоритма
    let raw_assignments = cover_and_augment(&mut grid, &mut steps, &mut step_num);

    // Отбрасываем фиктивные строки/столбцы, сортируем по номеру строки и считаем итоговую стоимость
    let mut assignments = Vec::new();
    let mut total_cost = 0.0;

    for (r, c) in raw_assignments {
        if r < orig_rows && c < orig_cols {
            assignments.push((r, c));
            total_cost += input[r][c];
        }
    }
    assignments.sort();

    Ok(AssignmentResult {
        total_cost,
        assignments,
        steps,
    })
}

// Тестирование

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_classic_minimization() {
        // Оптимальные пары: (0, 1) -> 1.0, (1, 0) -> 2.0, (2, 2) -> 2.0. Сумма = 5.0
        let matrix = vec![
            vec![4.0, 1.0, 3.0],
            vec![2.0, 0.0, 5.0],
            vec![3.0, 2.0, 2.0],
        ];

        let result = solve(matrix, false).expect("Алгоритм должен успешно решить задачу");

        assert!((result.total_cost - 5.0).abs() < EPS);
        assert_eq!(result.assignments, vec![(0, 1), (1, 0), (2, 2)]);
        assert!(!result.steps.is_empty());
    }

    #[test]
    fn test_maximization() {
        // Оптимальные пары для максимума: (0, 0) -> 4.0, (1, 2) -> 5.0, (2, 1) -> 2.0. Сумма = 11.0
        let matrix = vec![
            vec![4.0, 1.0, 3.0],
            vec![2.0, 0.0, 5.0],
            vec![3.0, 2.0, 2.0],
        ];

        let result = solve(matrix, true).expect("Алгоритм должен решить задачу максимизации");

        assert!((result.total_cost - 11.0).abs() < EPS);
        assert_eq!(result.assignments, vec![(0, 0), (1, 2), (2, 1)]);
    }

    #[test]
    fn test_rectangular_matrix() {
        // 2 исполнителя, 3 задачи -> одна задача останется неназначенной
        // Оптимально: (0, 1) -> 2.0, (1, 2) -> 1.0. Сумма = 3.0
        let matrix = vec![vec![10.0, 2.0, 8.0], vec![6.0, 5.0, 1.0]];

        let result = solve(matrix, false).expect("Прямоугольная матрица должна решаться корректно");

        assert!((result.total_cost - 3.0).abs() < EPS);
        assert_eq!(result.assignments, vec![(0, 1), (1, 2)]);
    }

    #[test]
    fn test_empty_matrix_error() {
        let matrix: Vec<Vec<f64>> = vec![];
        let result = solve(matrix, false);
        assert!(result.is_err());
    }
}
