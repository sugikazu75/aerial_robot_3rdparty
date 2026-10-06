import os.path
import sys
import glob
import subprocess
import shutil
import struct


MAX_STL_FACE_NUM = 200000

def run_subprocess(cmd):
    if sys.version.split(".")[0] == "2":
        subprocess.call(cmd, shell=True)
    if sys.version.split(".")[0] == "3":
        subprocess.run(cmd, shell=True)

def convert_mesh_to_stl(input_file, output_file):
    script_path = os.path.abspath(__file__)
    script_dir = os.path.dirname(script_path)
    filter_path = os.path.join(script_dir, "../config/filter.mxl")

    cmd = "xvfb-run -a meshlabserver -i {} -o {} -m binary -s {}".format(input_file, output_file, filter_path)
    run_subprocess(cmd)


def convert_dae_to_stl(input_file, output_file):
    """Backward-compatible name for callers which specifically convert DAE."""
    convert_mesh_to_stl(input_file, output_file)


def binary_stl_face_count(path):
    """Return the face count for a valid binary STL, otherwise None."""
    with open(path, "rb") as stream:
        header = stream.read(84)
    if len(header) != 84:
        return None
    face_num = struct.unpack("<I", header[80:84])[0]
    if os.path.getsize(path) != 84 + 50 * face_num:
        return None
    return face_num


def copy_or_convert_mesh_to_stl(input_file, output_file):
    """Copy a MuJoCo-compatible STL, converting/decimating when necessary."""
    face_num = binary_stl_face_count(input_file) if input_file.lower().endswith(".stl") else None
    if face_num is not None and face_num <= MAX_STL_FACE_NUM:
        shutil.copy2(input_file, output_file)
        return

    if face_num is not None:
        print("{} has {} faces; simplifying while copying".format(input_file, face_num))
    convert_mesh_to_stl(input_file, output_file)

    output_face_num = binary_stl_face_count(output_file)
    if output_face_num is None or not 0 < output_face_num <= MAX_STL_FACE_NUM:
        raise RuntimeError("Generated STL is invalid or too large: {}".format(output_file))
