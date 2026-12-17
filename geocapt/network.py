"""Shared, bounded HTTPS transport using the QGIS network configuration."""
import os
import tempfile
import time
from qgis.core import QgsNetworkAccessManager
from qgis.PyQt.QtCore import QEventLoop, QTimer, QUrl
from qgis.PyQt.QtNetwork import QNetworkRequest
from .resource_manager import CHUNK, Cancelled


class HttpError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(f'HTTP {code}')


def save_download(url, destination, feedback, hosts, limit):
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=os.path.dirname(destination), delete=False) as stream:
            temp = stream.name
            for block in download(url, limit, feedback, hosts):
                stream.write(block)
        os.replace(temp, destination)
    finally:
        if temp and os.path.exists(temp):
            os.unlink(temp)


def download(url, limit, feedback, hosts=None):
    """Stream through the thread-local QGIS network manager, with bounded redirects."""
    address = QUrl(url)
    for _ in range(5):
        if (address.scheme() != 'https' or address.userInfo() or address.port(443) != 443
                or address.host() not in (hosts or ('github.com', 'release-assets.githubusercontent.com',
                                          'objects.githubusercontent.com'))):
            raise ValueError('HTTPS host')
        req = QNetworkRequest(address)
        attrs = QNetworkRequest.Attribute
        req.setAttribute(attrs.RedirectPolicyAttribute,
                         QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
        reply = QgsNetworkAccessManager.instance().get(req)
        reply.setReadBufferSize(CHUNK * 2)
        loop = QEventLoop()
        timer = QTimer()
        timer.timeout.connect(loop.quit)
        reply.readyRead.connect(loop.quit)
        reply.finished.connect(loop.quit)
        timer.start(150)
        last = time.monotonic()
        count = 0
        try:
            while True:
                if feedback.isCanceled():
                    raise Cancelled()
                if time.monotonic() - last > 60:
                    raise TimeoutError('HTTPS timeout')
                status = reply.attribute(attrs.HttpStatusCodeAttribute)
                target = reply.attribute(attrs.RedirectionTargetAttribute)
                if target and status in (301, 302, 303, 307, 308):
                    address = address.resolved(target)
                    break
                if status and status != 200:
                    raise HttpError(status)
                if reply.bytesAvailable() and status == 200:
                    data = bytes(reply.read(CHUNK))
                    count += len(data)
                    if not data or count > limit:
                        raise ValueError('HTTP size')
                    last = time.monotonic()
                    yield data
                elif reply.isFinished():
                    if status != 200 or reply.error() != reply.NetworkError.NoError:
                        raise ValueError('HTTPS: {} {} {}'.format(address.host(), status, reply.error()))
                    if not count:
                        raise ValueError("Empty response")
                    return
                else:
                    loop.exec() if hasattr(loop, 'exec') else loop.exec_()
        finally:
            timer.stop()
            if not reply.isFinished():
                reply.abort()
            reply.deleteLater()
    raise ValueError('HTTPS redirects')
