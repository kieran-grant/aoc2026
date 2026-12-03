def read_file(file_name: str) -> str:
    f = open(file_name, "r")
    contents = f.read().strip()
    f.close()
    return contents
