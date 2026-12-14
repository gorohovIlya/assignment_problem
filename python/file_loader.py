import csv


def _detect_delimiter(sample):
    lines = [line for line in sample.splitlines() if line.strip()]
    best = ","
    best_score = -1
    for delimiter in (";", "\t", ","):
        counts = [len(next(csv.reader([line], delimiter=delimiter))) for line in lines]
        if not counts:
            continue
        consistent = all(count > 1 for count in counts) and len(set(counts)) == 1
        score = sum(counts) + (100 if consistent else 0)
        if score > best_score:
            best, best_score = delimiter, score
    return best


def load_efficiency_table(path, works_limit, workers_limit):
    with open(path, encoding="utf-8-sig", newline="") as file:
        sample = file.read(4096)
        file.seek(0)
        delimiter = _detect_delimiter(sample)
        rows = [row for row in csv.reader(file, delimiter=delimiter) if any(cell.strip() for cell in row)]

    if len(rows) < 2:
        raise ValueError("В файле нужна строка с номерами работ и хотя бы одна строка работника")

    works = [cell.strip() for cell in rows[0][1:]]
    if len(works) != works_limit:
        raise ValueError(f"Ожидалось работ: {works_limit}, в файле: {len(works)}")

    workers = []
    values = []
    for index, row in enumerate(rows[1:], start=2):
        if len(row) != works_limit + 1:
            raise ValueError(
                f"Строка {index}: ожидалось полей: {works_limit + 1}, получено: {len(row)}"
            )
        workers.append(row[0].strip())
        try:
            values.append([float(cell.strip().replace(",", ".")) for cell in row[1:]])
        except ValueError:
            raise ValueError(f"Строка {index}: неверное число в таблице эффективности") from None

    if len(workers) != workers_limit:
        raise ValueError(f"Ожидалось работников: {workers_limit}, в файле: {len(workers)}")
    return works, workers, values
