"""Open the setup archive inside the Windows program.

Windows keeps the icon behind the archive, and Python looks for an archive's end only in the last 64 KB of a file. So cut the program
after the archive's end first. As a program: launcher_zip.py PROGRAM FOLDER unpacks it."""
import io
from pathlib import Path
import struct
import sys
import zipfile


def launcher_zip(data):
    end = data.rfind(b"PK\x05\x06")  # the outer archive ends last, behind the runtime's archive that lies in it
    if end < 0:
        raise ValueError("No archive in the program")
    return zipfile.ZipFile(io.BytesIO(data[:end + 22 + struct.unpack_from("<H", data, end + 20)[0]]))


if __name__ == "__main__":
    with launcher_zip(Path(sys.argv[1]).read_bytes()) as archive:
        archive.extractall(sys.argv[2])
