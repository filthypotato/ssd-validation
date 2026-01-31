#!/usr/bin/env python3
import json
import subprocess


def run_cmd(cmd: list[str]) -> str:  # returning string
    result = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise RuntimeError(
            f"Command failed: {' '.join(cmd)}\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}\n"
        )
    return result.stdout

def parse_nvme_list(output: str) -> str:
    for line in output.splitlines():
        line = line.strip()
        if line.startswith("/dev/nvme"):
            return line.split()[0]
    raise RuntimeError("No NVMe device found")

def find_first_nvme_namespace() -> str:
    return parse_nvme_list(run_cmd(["nvme", "list"]))

def get_smart_log(dev: str) -> dict:
    ctrl = dev.rsplit("n", 1)[0]  # "/dev/nvme0n1" -> "/dev/nvme0"
    out = run_cmd(["sudo", "nvme", "smart-log", "-o", "json", ctrl])
    return json.loads(out)

def get_int(smart_dict: dict, key: str) -> int:  # readable type int
    if key not in smart_dict:
        raise RuntimeError(
            f"SMART JSON missing key: {key}. Available keys: {list(smart_dict.keys())}"
        )
    return int(smart_dict[key])

def celsius_to_fahrenheit(temp_c: int | float) -> float:
    return (temp_c * 9 / 5) + 32

def check_temp(smart: dict, max_c: int = 80) -> int:
    temp_raw = get_int(smart, "temperature")  # often Kelvin in JSON
    temp_c = temp_raw - 273 if temp_raw > 200 else temp_raw

    if temp_c >= max_c:
        raise RuntimeError(f"Fail: temp too high ({temp_c} C)")


    return temp_c

def get_media_errors(smart: dict):
    media_errors = get_int(smart, "media_errors")
    if media_errors != 0:
        raise RuntimeError(f"Fail: media_errors is non-zero ({media_errors})")
    return media_errors


def main() -> None:
    dev = find_first_nvme_namespace()
    print(f"Found NVMe device: {dev}")

    smart = get_smart_log(dev)
    temp_c = check_temp(smart)
    temp_f = celsius_to_fahrenheit(temp_c)

    media_errors = get_media_errors(smart)

    print("Pass: basic SMART checks")
    print(f"Temperature: {temp_c} C")
    print(f"Temperature: {temp_f} F")
    print(f"Media errors: {media_errors}")


if __name__ == "__main__":
    main()
