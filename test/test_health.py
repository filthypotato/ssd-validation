from health_check import check_temp, run_cmd, find_first_nvme_namespace, parse_nvme_list
import pytest



# cmd testing
def test_run_cmd():
    result = run_cmd(["echo", "test_fun"])
    assert result == "test_fun\n"

def test_run_cmd_returns_stdout():
    result = run_cmd(["ls", "-la"])
    assert isinstance(result, str)
    assert len(result) > 0

def test_run_cmd_raise_failure():
    with pytest.raises(RuntimeError) as exc_info:
        run_cmd(["ls", "directory/that/does/not/exist"])

    error_message = str(exc_info.value)
    assert "Command failed:" in error_message
    assert "ls" in error_message

def test_run_cmd_multi_args():
    result = run_cmd(["echo", "nvme", "list"])
    assert result == "nvme list\n"

def test_run_cmd_empty_output():
    result = run_cmd(["true"])
    assert result == ""

def test_cmd_with_grep():
    result = run_cmd(["echo", "testing"])
    assert "testing" in result


# nvme parsing and finding tests
@pytest.mark.parametrize(
    "output, expected",
    [
        ("/dev/nvme0n1 Samsung", "/dev/nvme0n1"),
        ("foo\n/dev/nvme1n1 Intel", "/dev/nvme1n1"),
    ],
)
def test_parse_nvme_list_found(output, expected):
    assert parse_nvme_list(output) == expected

def test_parse_nvme_list_not_found():
    with pytest.raises(RuntimeError):
        parse_nvme_list("only sata disks here")

























# check temps
def test_check_temp_kelvin():
    smart = {"temperature": 300}
    assert check_temp(smart) == 27

def test_check_temp_celsius():
    smart = {"temperature": 45}
    assert check_temp(smart) == 45

def test_check_temp_too_hot():
    smart = {"temperature": 360}
    with pytest.raises(RuntimeError):
        check_temp(smart)
