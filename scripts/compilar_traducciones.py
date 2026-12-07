from pathlib import Path
import ast
import struct


def read_po(path):
    messages = {}
    msgid = msgstr = None
    active = None

    def save():
        if msgid is not None and msgstr is not None:
            messages[msgid] = msgstr

    for line in path.read_text(encoding="utf-8").splitlines() + [""]:
        line = line.strip()
        if line.startswith("msgid "):
            save()
            msgid, msgstr, active = ast.literal_eval(line[6:]), None, "msgid"
        elif line.startswith("msgstr "):
            msgstr, active = ast.literal_eval(line[7:]), "msgstr"
        elif line.startswith('"') and active:
            value = ast.literal_eval(line)
            if active == "msgid":
                msgid += value
            else:
                msgstr += value
        elif not line:
            save()
            msgid = msgstr = active = None
    return messages


for po_path in Path("locale").glob("*/LC_MESSAGES/django.po"):
    messages = read_po(po_path)
    ids = sorted(messages)
    originals = b"\0".join(key.encode("utf-8") for key in ids) + b"\0"
    translations = b"\0".join(messages[key].encode("utf-8") for key in ids) + b"\0"
    n = len(ids)
    o_offset = 28 + n * 16
    t_offset = o_offset + len(originals)
    o_table = []
    t_table = []
    offset = 0
    for key in ids:
        value = key.encode("utf-8")
        o_table.append((len(value), o_offset + offset))
        offset += len(value) + 1
    offset = 0
    for key in ids:
        value = messages[key].encode("utf-8")
        t_table.append((len(value), t_offset + offset))
        offset += len(value) + 1
    header = struct.pack("<7I", 0x950412DE, 0, n, 28, 28 + n * 8, 0, 0)
    tables = b"".join(struct.pack("<2I", *entry) for entry in o_table + t_table)
    mo_path = po_path.with_suffix(".mo")
    mo_path.write_bytes(header + tables + originals + translations)
    print(f"{mo_path}: {n} strings")
