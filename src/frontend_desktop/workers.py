from PyQt5.QtCore import QObject, QThread, pyqtSignal


class _WorkerSignals(QObject):
    finished = pyqtSignal(object)   # result data
    error = pyqtSignal(Exception)   # exception


class ApiWorker(QThread):
    """Runs an API call in a background thread to keep the UI responsive."""

    def __init__(self, func, *args, on_success=None, on_error=None, **kwargs):
        super().__init__()
        self._func = func
        self._args = args
        self._kwargs = kwargs
        self._signals = _WorkerSignals()
        if on_success:
            self._signals.finished.connect(on_success)
        if on_error:
            self._signals.error.connect(on_error)

    def run(self):
        try:
            result = self._func(*self._args, **self._kwargs)
            self._signals.finished.emit(result)
        except Exception as e:
            self._signals.error.emit(e)
