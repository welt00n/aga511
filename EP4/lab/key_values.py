def parse_key_values(text):
    values = {}
    for pair in text.split():
        if "=" not in pair:
            continue
        key, value = pair.split("=", 1)
        for convert in (int, float, str):
            try:
                values[key] = convert(value)
                break
            except ValueError:
                pass
    return values


def lines_of_kind(output, kind):
    return [parse_key_values(line) for line in output.splitlines() if line.startswith(kind + " ")]
