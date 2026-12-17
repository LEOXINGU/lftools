# -*- coding: utf-8 -*-

"""
Easy_exportASCII.py
***************************************************************************
*                                                                         *
*   This program is free software; you can redistribute it and/or modify  *
*   it under the terms of the GNU General Public License as published by  *
*   the Free Software Foundation; either version 2 of the License, or     *
*   (at your option) any later version.                                   *
*                                                                         *
***************************************************************************
"""
__author__ = 'Leandro França'
__date__ = '2023-08-22'
__copyright__ = '(C) 2023, Leandro França'

from qgis.core import (
    Qgis,
    QgsApplication,
    QgsExpression,
    QgsExpressionContext,
    QgsExpressionContextScope,
    QgsExpressionContextUtils,
    QgsProcessingAlgorithm,
    QgsProcessingException,
    QgsProcessingFeatureSourceDefinition,
    QgsProcessingParameterBoolean,
    QgsProcessingParameterExpression,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterField,
    QgsProcessingParameterFile,
    QgsProcessingParameterString,
    QgsProject,
)
from lftools.geocapt.imgs import Imgs
from lftools.translations.translate import translate
import os
from qgis.PyQt.QtGui import QIcon

class ExportASCII(QgsProcessingAlgorithm):

    LOC = QgsApplication.locale()[:2]

    def tr(self, *string):
        return translate(string, self.LOC)

    def createInstance(self):
        return ExportASCII()

    def name(self):
        return 'ExportASCII'.lower()

    def displayName(self):
        return self.tr('Export expression as ASCII', 'Exportar expressão como ASCII')

    def group(self):
        return self.tr('Easy', 'Mão na roda')

    def groupId(self):
        return 'easy'

    def tags(self):
        return 'GeoOne,mão na roda,easy,fácil,ASCII,atributos,attributes,expressions,expressão,concatenar,concatenate,functions,funções'.split(',')

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'images/easy.png'))

    txt_en = 'This tool exports one or several files in standard text file (ASCII) based on an expression considering the attributes of a layer.'
    txt_pt = 'Esta ferramenta exporta um ou vários arquivos no padrão de arquivo texto (ASCII) baseada em uma expressão considerando os atributos de uma camada.'
    figure = 'images/tutorial/easy_expr_ascii.jpg'

    def shortHelpString(self):
        social_BW = Imgs().social_BW
        footer = '''<div align="center">
                      <img src="'''+ os.path.join(os.path.dirname(os.path.dirname(__file__)), self.figure) +'''">
                      </div>
                      <div align="right">
                      <p align="right">
                      <b>'''+self.tr('Author: Leandro Franca', 'Autor: Leandro França')+'''</b>
                      </p>'''+ social_BW + '''</div>
                    </div>'''
        return self.tr(self.txt_en, self.txt_pt) + footer

    LAYER = 'LAYER'
    ATT = 'ATT' # nome para o arquivo
    EXPR = 'EXPR' # expressão para ser salva
    UNIQUE = 'UNIQUE' # arquivo único
    ORDER = 'ORDER' # campo de ordenação
    FORMAT = 'FORMAT' # formato de saída
    FOLDER = 'FOLDER' # pasta de saída

    def initAlgorithm(self, config=None):

        # INPUTS
        self.addParameter(
            QgsProcessingParameterFeatureSource(
                self.LAYER,
                self.tr('Input layer', 'Camada de entrada'),
                [Qgis.ProcessingSourceType.TypeVector]
            )
        )

        self.addParameter(
            QgsProcessingParameterField(
                self.ATT,
                self.tr('Output file name', 'Nome do arquivo de saída'),
                parentLayerParameterName = self.LAYER
            )
        )

        self.addParameter(
            QgsProcessingParameterExpression(
                self.EXPR,
                self.tr('Expression to be written', 'Expressão a ser escrita'),
                parentLayerParameterName = self.LAYER
            )
        )

        self.addParameter(
            QgsProcessingParameterBoolean(
                self.UNIQUE,
                self.tr('Write to single file', 'Escrever em arquivo único'),
                defaultValue = False
            )
        )

        self.addParameter(
            QgsProcessingParameterField(
                self.ORDER,
                self.tr('Sort field', 'Campo de ordenação'),
                parentLayerParameterName = self.LAYER
            )
        )

        self.addParameter(
            QgsProcessingParameterString(
                self.FORMAT,
                self.tr('Output file format', 'Formato do arquivo de saída'),
                defaultValue = '.html'
            )
        )

        # OUTPUT
        self.addParameter(
            QgsProcessingParameterFile(
                self.FOLDER,
                self.tr('Destination folder', 'Pasta de destino'),
                behavior = Qgis.ProcessingFileParameterBehavior.Folder
            )
        )

    def processAlgorithm(self, parameters, context, feedback):

        layer = self.parameterAsSource(
            parameters,
            self.LAYER,
            context
        )
        if layer is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.LAYER))

        layer_real = self.parameterAsVectorLayer(parameters, self.LAYER, context)

        # Quando usa "feições selecionadas", o parâmetro pode vir como QgsProcessingFeatureSourceDefinition
        if layer_real is None:
            param_layer = parameters[self.LAYER]

            if isinstance(param_layer, QgsProcessingFeatureSourceDefinition):
                source = param_layer.source.staticValue()
                layer_real = QgsProject.instance().mapLayer(source)

            elif isinstance(param_layer, str):
                layer_real = QgsProject.instance().mapLayer(param_layer)

        campo = self.parameterAsFields(
            parameters,
            self.ATT,
            context
        )
        if campo:
            campo = campo[0]
            campo_idx = layer.fields().indexFromName(campo)
        else:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.ATT))

        expr = self.parameterAsString(
            parameters,
            self.EXPR,
            context
        )
        if expr is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.EXPR))
        expr = QgsExpression(expr)

        formato = self.parameterAsString(
            parameters,
            self.FORMAT,
            context
        )
        if formato is None:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.FORMAT))
        if formato[0] != '.':
            formato = '.' + str(formato)
        nova_linha = '<br>' if formato == '.html' else '\n'

        unico = self.parameterAsBool(
            parameters,
            self.UNIQUE,
            context
        )

        pasta = self.parameterAsFile(
            parameters,
            self.FOLDER,
            context
        )

        ordem = self.parameterAsFields(
            parameters,
            self.ORDER,
            context
        )

        if ordem:
            ordem = ordem[0]
            ordem_idx = layer.fields().indexFromName(ordem)
        else:
            raise QgsProcessingException(self.invalidSourceError(parameters, self.ORDER))

        if unico:
            output = os.path.join(pasta, str(campo) + formato)
            arq = open(output, 'w')
            dic = {}

        Percent = 100.0/layer.featureCount() if layer.featureCount()>0 else 0
        for current, feat in enumerate(layer.getFeatures()):
            nome = str(feat[campo]) + formato
            att = feat.attributes()

            contexto = QgsExpressionContext()

            scope_feat = QgsExpressionContextScope("feature")
            scope_feat.setFeature(feat)

            scopes = [
                QgsExpressionContextUtils.globalScope(),
                QgsExpressionContextUtils.projectScope(QgsProject.instance())
            ]

            if layer_real is not None:
                scope_feat.setVariable('layer_id', layer_real.id())
                scopes.append(QgsExpressionContextUtils.layerScope(layer_real))

            scopes.append(scope_feat)
            contexto.appendScopes(scopes)

            contexto.setFeature(feat)
            texto_expr = str(expr.evaluate(contexto))

            if not unico:
                output = os.path.join(pasta, nome)
                arq = open(output, 'w')
                arq.write(texto_expr)
                arq.close()
            else:
                nome_seq = feat[ordem]
                if nome_seq not in dic:
                    dic[nome_seq] = [texto_expr + nova_linha]
                else:
                    dic[nome_seq] = dic[nome_seq] + [texto_expr + nova_linha]

            if feedback.isCanceled():
                break
            feedback.setProgress(int((current+1) * Percent))

        # Fechar arquivo
        if unico:
            # Preencher a partir do dicionário
            # ordenar a partir do atributo
            itens = list(dic.keys())
            itens.sort()
            for item in itens:
                lista_txt = dic[item]
                for texto in lista_txt:
                    arq.write(texto)
            arq.close()

        feedback.pushInfo(self.tr('Operation completed successfully!', 'Operação finalizada com sucesso!'))
        feedback.pushInfo(self.tr('Leandro França - Eng Cart', 'Leandro Franca - Cartographic Engineer'))
        from qgis.PyQt.QtCore import QUrl
        from qgis.PyQt.QtGui import QDesktopServices
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.abspath(pasta))):
            feedback.reportError(pasta)
        return {self.FOLDER: pasta}
