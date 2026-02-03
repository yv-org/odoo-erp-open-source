from lxml import etree


def parse_fa3_bill_xml(xml_content):
    root = etree.fromstring(xml_content)

    def get_value(node, xpath):
        res_node = node.find(xpath)
        return res_node.text if res_node is not None else None

    vendor_nip = get_value(root, '{*}Podmiot1/{*}DaneIdentyfikacyjne/{*}NIP')
    vendor_name = get_value(root, '{*}Podmiot1/{*}DaneIdentyfikacyjne/{*}Nazwa')
    invoice_date = get_value(root, '{*}Fa/{*}P_1')
    invoice_number = get_value(root, '{*}Fa/{*}P_2')
    currency_code = get_value(root, '{*}Fa/{*}KodWaluty')
    move_line_nodes = root.find("{*}Fa/{*}FaWiersz")

    lines = []

    if move_line_nodes is not None:
        lines = [
            {
                'name': get_value(line_node, '{*}P_7') or '/',
                'quantity': float(get_value(line_node, '{*}P_8B') or 0.0),
                'price_unit': float(get_value(line_node, '{*}P_9A') or 0.0),
                'tax_name': get_value(line_node, '{*}P_12') or 0.0,
            }
            for line_node in move_line_nodes
        ]

    return {
        'vendor_nip': vendor_nip,
        'vendor_name': vendor_name,
        'invoice_date': invoice_date,
        'invoice_number': invoice_number,
        'currency_code': currency_code,
        'lines': lines,
    }
