"""Run a local program directly through Qt, without a command interpreter."""
import os
from pathlib import Path
import time


def execute(program, arguments, *, cwd=None, stdin=None, stdout=None, log=None,
            check=None, timeout=None, capture=False):
    from qgis.PyQt.QtCore import QProcess, QIODevice
    path = Path(program)
    if not path.is_absolute() or not path.is_file():
        raise FileNotFoundError(str(path))
    if os.name == 'nt' and path.suffix.lower() != '.exe':
        raise ValueError(str(path))
    args = [str(value) for value in arguments]
    if any(chr(0) in value for value in args):
        raise ValueError('NUL')
    proc = QProcess()
    if cwd is not None:
        proc.setWorkingDirectory(str(cwd))
    proc.setStandardInputFile(str(stdin) if stdin else QProcess.nullDevice())
    if stdout is not None:
        proc.setStandardOutputFile(str(stdout))
    elif log:
        proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        proc.setStandardOutputFile(str(log), QIODevice.OpenModeFlag.Append)
    elif not capture:
        proc.setStandardOutputFile(QProcess.nullDevice())
    if log and stdout is not None:
        proc.setStandardErrorFile(str(log), QIODevice.OpenModeFlag.Append)
    elif not log and not capture:
        proc.setStandardErrorFile(QProcess.nullDevice())
    if capture:
        proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
    started = time.monotonic()
    tail = b''
    proc.start(str(path), args)
    try:
        if not proc.waitForStarted(30000):
            raise OSError(proc.errorString())
        while proc.state() != QProcess.ProcessState.NotRunning:
            proc.waitForFinished(150)
            if capture:
                tail = (tail + bytes(proc.readAllStandardOutput()))[-4096:]
            if check:
                check()
            if timeout and time.monotonic() - started > timeout:
                raise TimeoutError(path.name)
        if proc.exitStatus() != QProcess.ExitStatus.NormalExit:
            raise OSError(path.name + ': ' + proc.errorString())
        if capture:
            tail = (tail + bytes(proc.readAllStandardOutput()))[-4096:]
            return proc.exitCode(), tail.decode('utf8', 'replace').strip()
        return proc.exitCode()
    finally:
        if proc.state() != QProcess.ProcessState.NotRunning:
            proc.kill()
            proc.waitForFinished(5000)
