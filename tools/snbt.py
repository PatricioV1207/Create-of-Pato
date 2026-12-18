"""Lector mínimo de SNBT tal como lo escribe FTB Quests. Los números quedan como texto."""


def _tokens(s: str):
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in " \t\r\n,":
            i += 1
        elif c in "{}[]:":
            yield c
            i += 1
        elif c == '"':
            j, buf = i + 1, []
            while s[j] != '"':
                if s[j] == "\\":
                    buf.append(s[j + 1])
                    j += 2
                else:
                    buf.append(s[j])
                    j += 1
            yield ("S", "".join(buf))
            i = j + 1
        else:
            j = i
            while j < n and s[j] not in ' \t\r\n,{}[]:"':
                j += 1
            yield ("A", s[i:j])
            i = j


def parse(texto: str):
    toks = list(_tokens(texto))
    pos = 0

    def valor():
        nonlocal pos
        t = toks[pos]
        if t == "{":
            pos += 1
            d = {}
            while toks[pos] != "}":
                clave = toks[pos][1]
                pos += 1
                if toks[pos] != ":":
                    raise ValueError(f"se esperaba ':' tras {clave!r}")
                pos += 1
                d[clave] = valor()
            pos += 1
            return d
        if t == "[":
            pos += 1
            lista = []
            if isinstance(toks[pos], tuple) and toks[pos][1] in ("I;", "B;", "L;"):
                pos += 1
            while toks[pos] != "]":
                lista.append(valor())
            pos += 1
            return lista
        pos += 1
        return t[1]

    return valor()
