"""UDF schema constants used by the exporter."""

UDF_TEMPLATE_VERSION = "1.8"
UDF_RESOLVER_NAME = "hvl-default"
UDF_DEFAULT_NUMBER_TYPE = "NUMBER_TYPE_NUMBER_DOT"

UDF_PAGE_FORMAT = {
    "mediaSizeName": "1",
    "leftMargin": "42.525000000000006",
    "rightMargin": "42.525000000000006",
    "topMargin": "42.525000000000006",
    "bottomMargin": "42.52500000000006",
    "paperOrientation": "1",
    "headerFOffset": "20.0",
    "footerFOffset": "20.0",
}

UDF_STYLE_DEFAULT = {
    "name": "default",
    "description": "Geçerli",
    "family": "Dialog",
    "size": "12",
    "bold": "false",
    "italic": "false",
    "foreground": "-13421773",
}

UDF_STYLE_BODY = {
    "name": UDF_RESOLVER_NAME,
    "family": "Times New Roman",
    "size": "12",
    "description": "Gövde",
}
