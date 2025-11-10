import xml.etree.ElementTree as ET
from typing import List, Dict, Optional

class XMLParser:
    """XML parser for importing order transaction records."""
    
    @staticmethod
    def parse_xml(file_path: str) -> List[Dict]:
        """
        Parse a TransactionRequest XML file and extract orders.
        
        Expected XML format:
        <TransactionRequest>
            <Orders>
                <Order seq="1">
                    <ReferenceNum>...</ReferenceNum>
                    <CountryCode>...</CountryCode>
                    <Address>...</Address>
                    <Customer>...</Customer>
                    <OrderLines>...</OrderLines>
                </Order>
                ...
            </Orders>
        </TransactionRequest>
        
        Returns a list of order dictionaries.
        """
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            orders = []
            
            # Find the Orders element
            orders_elem = root.find('Orders')
            if orders_elem is None:
                raise ValueError("No <Orders> element found in XML")
            
            # Parse each Order
            for order_elem in orders_elem.findall('Order'):
                order = XMLParser._parse_order_element(order_elem)
                if order:
                    orders.append(order)
            
            return orders
            
        except ET.ParseError as e:
            raise ValueError(f"Invalid XML format: {e}")
        except Exception as e:
            raise ValueError(f"Error parsing XML: {e}")
    
    @staticmethod
    def _parse_order_element(order_elem: ET.Element) -> Optional[Dict]:
        """Extract all data from an Order element."""
        order = {
            'seq': order_elem.get('seq'),
            'reference_num': XMLParser._get_text(order_elem, 'ReferenceNum'),
            'country_code': XMLParser._get_text(order_elem, 'CountryCode'),
            'address': None,
            'customer': None,
            'order_lines': []
        }
        
        # Parse Address
        address_elem = order_elem.find('Address')
        if address_elem is not None:
            order['address'] = {
                'full_name': XMLParser._get_text(address_elem, 'FullName'),
                'address_type': XMLParser._get_text(address_elem, 'AddressType'),
                'address_line1': XMLParser._get_text(address_elem, 'AddressLine1'),
                'address_line2': XMLParser._get_text(address_elem, 'AddressLine2')
            }
        
        # Parse Customer
        customer_elem = order_elem.find('Customer')
        if customer_elem is not None:
            order['customer'] = {
                'customer_code': XMLParser._get_text(customer_elem, 'CustomerCode'),
                'first_name': XMLParser._get_text(customer_elem, 'FirstName'),
                'last_name': XMLParser._get_text(customer_elem, 'LastName'),
                'phone': XMLParser._get_text(customer_elem, 'Phone'),
                'email': XMLParser._get_text(customer_elem, 'Email')
            }
        
        # Parse OrderLines
        order_lines_elem = order_elem.find('OrderLines')
        if order_lines_elem is not None:
            for line_elem in order_lines_elem.findall('OrderLine'):
                line = {
                    'seq': line_elem.get('seq'),
                    'item_num': XMLParser._get_text(line_elem, 'ItemNum'),
                    'item_description': XMLParser._get_text(line_elem, 'ItemDescription')
                }
                order['order_lines'].append(line)
        
        return order if order['reference_num'] else None
    
    @staticmethod
    def _get_text(parent: ET.Element, tag: str) -> str:
        """Safely get text from a child element."""
        elem = parent.find(tag)
        return elem.text.strip() if elem is not None and elem.text else ""