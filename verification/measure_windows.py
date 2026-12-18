"""Time the full Windows reproduction, including all child processes.

Run with the same interpreter and TeX environment as run_all.py. Use a new
checkout for a cold run. This utility preserves the runner's normal cache.
"""
import ctypes as ct
from ctypes import wintypes as wt
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
COMMAND = ["run_all.py", "--level", "3", "--nproc", "10"]


class Accounting(ct.Structure):
    # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION. Time units are 100 ns.
    _fields_ = [(k, ct.c_int64) for k in ("user", "kernel", "period_user", "period_kernel")] + [
        (k, wt.DWORD) for k in ("faults", "total", "active", "terminated")]


def main():
    if sys.platform != "win32":
        raise SystemExit("This optional CPU timer uses Windows Job Objects.")
    kernel = ct.WinDLL("kernel32", use_last_error=True)

    def api(name, result, *args):
        f = getattr(kernel, name)
        f.argtypes, f.restype = args, result
        return f

    create = api("CreateJobObjectW", wt.HANDLE, ct.c_void_p, wt.LPCWSTR)
    assign = api("AssignProcessToJobObject", wt.BOOL, wt.HANDLE, wt.HANDLE)
    query = api("QueryInformationJobObject", wt.BOOL, wt.HANDLE, ct.c_int,
                ct.c_void_p, wt.DWORD, ct.c_void_p)
    close = api("CloseHandle", wt.BOOL, wt.HANDLE)
    job = create(None, None)
    if not job:
        raise ct.WinError(ct.get_last_error())
    try:
        # The waiting helper cannot spawn a worker before entering the job.
        helper = ("import subprocess,sys; sys.exit(subprocess.call([sys.executable,*sys.argv[1:]])"
                  " if sys.stdin.read(1)=='Y' else 101)")
        with subprocess.Popen([sys.executable, "-c", helper, *COMMAND],
                              cwd=ROOT, stdin=subprocess.PIPE) as child:
            if not assign(job, int(child._handle)):
                error = ct.get_last_error()
                child.stdin.close()
                raise ct.WinError(error)
            start = time.perf_counter()
            when = datetime.now(timezone.utc).isoformat()
            child.stdin.write(b"Y")
            child.stdin.close()
            status = child.wait()
            elapsed = time.perf_counter() - start
            info = Accounting()
            if not query(job, 1, ct.byref(info), ct.sizeof(info), None):
                raise ct.WinError(ct.get_last_error())
            record = dict(command="python " + " ".join(COMMAND), started_utc=when,
                          utc=datetime.now(timezone.utc).isoformat(), wall_s=round(elapsed, 3),
                          user_s=info.user/1e7, kernel_s=info.kernel/1e7, processes=info.total,
                          active=info.active, cpu_hours=(info.user+info.kernel)/3.6e10,
                          exit=status)
            print(json.dumps(record, indent=2))
            return status
    finally:
        close(job)


if __name__ == "__main__":
    sys.exit(main())
