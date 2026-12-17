"""Native Processing date/time parameters with editable whole seconds."""
from qgis.core import QgsProcessingParameterDateTime


def datetime_seconds(*args, **kwargs):
    """Keep algorithm execution and serialization independent of the GUI."""
    parameter = QgsProcessingParameterDateTime(*args, **kwargs)
    parameter.setMetadata({'widget_wrapper': {'class': __name__ + '.SecondsWrapper'}})
    return parameter


class SecondsWrapper:
    """Return the original QGIS wrapper, including the Modeler's source controls."""

    def __new__(cls, param, dialog, row=0, col=0):
        from qgis.gui import QgsGui, QgsProcessingGui
        from qgis.PyQt.QtCore import QTimer
        from qgis.PyQt.QtWidgets import QDateTimeEdit
        from qgis.PyQt import sip

        registry = QgsGui.processingGuiRegistry()
        mode = type(dialog).__name__
        modeler = mode == 'ModelerParametersDialog'
        if modeler:
            wrapper = registry.createModelerParameterWidget(
                dialog.model, dialog.childId, param, dialog.context)
        else:
            types = QgsProcessingGui.WidgetType
            kind = types.Batch if mode == 'BatchAlgorithmDialog' else types.Standard
            wrapper = registry.createParameterWidgetWrapper(param, kind)
        wrapper.setDialog(dialog)

        def apply_format():
            if sip.isdeleted(wrapper):
                return
            widget = wrapper if modeler else wrapper.wrappedWidget()
            if widget is None:
                return
            editors = ([widget] if isinstance(widget, QDateTimeEdit)
                       else widget.findChildren(QDateTimeEdit))
            for editor in editors:
                editor.setDisplayFormat('dd/MM/yyyy HH:mm:ss')

        # Processing creates the editor after the factory returns the wrapper.
        QTimer.singleShot(0, apply_format)
        return wrapper
